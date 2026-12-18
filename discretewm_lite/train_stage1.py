"""Stage 1: train VQ reconstruction, localization and parity restoration."""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

import torch
from torch.nn import functional as F
from torch.utils.data import DataLoader

from .attacks import random_attack
from .checkpoint import save_checkpoint
from .config import ModelConfig
from .data import SpeechManifestDataset
from .losses import MultiResolutionSTFTLoss
from .models.blocks import random_frame_mask
from .models.model import DiscreteWMLite
from .training import JsonlLogger, read_training_config, resolve_device, seed_everything


def stage1_batch(model, batch, stft_loss, weights, attack=True):
    waveform = batch["waveform"]
    config = model.config
    ratio = random.uniform(config.mask_ratio_min, config.mask_ratio_max)
    log_magnitude, phase = model.stft(waveform)
    mask = random_frame_mask(
        waveform.shape[0], log_magnitude.shape[1], ratio, waveform.device
    )
    encoded = model.encode(log_magnitude)
    reconstructed = model.decode_tokens(
        encoded["indices"], log_magnitude, mask, encoded["quantized"]
    )
    restored_waveform = model.stft.inverse(reconstructed, phase, waveform.shape[-1])
    attacked_waveform = random_attack(restored_waveform) if attack else restored_waveform
    restored_magnitude, _ = model.stft(attacked_waveform)
    localizer_logits = model.localizer(restored_magnitude)
    restorer_logits = model.restorer(restored_magnitude)

    spectral_reconstruction = F.l1_loss(reconstructed[mask], log_magnitude[mask])
    multiresolution = stft_loss(restored_waveform, waveform)
    localization = F.binary_cross_entropy_with_logits(localizer_logits, mask.float())
    parity_targets = (encoded["indices"] % 2).float()
    restoration = F.binary_cross_entropy_with_logits(restorer_logits, parity_targets)
    vq_loss = encoded["codebook_loss"] + encoded["commitment_loss"]
    total = (
        weights["spectral"] * spectral_reconstruction
        + weights["multiresolution"] * multiresolution
        + weights["vq"] * vq_loss
        + weights["localization"] * localization
        + weights["restoration"] * restoration
    )
    metrics = {
        "loss": total.detach(),
        "spectral_loss": spectral_reconstruction.detach(),
        "multiresolution_loss": multiresolution.detach(),
        "vq_loss": vq_loss.detach(),
        "localization_loss": localization.detach(),
        "restoration_loss": restoration.detach(),
        "codebook_perplexity": encoded["perplexity"].detach(),
        "codebook_usage": encoded["usage"].detach(),
        "localization_accuracy": ((localizer_logits > 0) == mask).float().mean().detach(),
        "restoration_accuracy": ((restorer_logits > 0).long() == parity_targets.long()).float().mean().detach(),
        "masked_restoration_accuracy": ((restorer_logits[mask] > 0).long() == parity_targets[mask].long()).float().mean().detach(),
    }
    return total, metrics


def float_metrics(metrics):
    return {key: float(value) for key, value in metrics.items()}


def evaluate(model, loader, device, stft_loss, weights, max_batches):
    model.eval()
    sums, count = {}, 0
    with torch.no_grad():
        for batch in loader:
            batch["waveform"] = batch["waveform"].to(device)
            _, metrics = stage1_batch(model, batch, stft_loss, weights, attack=False)
            for key, value in metrics.items():
                sums[key] = sums.get(key, 0.0) + float(value)
            count += 1
            if count >= max_batches:
                break
    model.train()
    if not count:
        raise ValueError("Validation loader produced no batches")
    return {key: value / count for key, value in sums.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/stage1.yaml")
    parser.add_argument("--device", default=None)
    parser.add_argument("--max-steps", type=int, default=None, help="Smoke-test override")
    args = parser.parse_args()
    config = read_training_config(args.config)
    training = config["training"]
    data = config["data"]
    seed_everything(int(training.get("seed", 42)))
    device = resolve_device(args.device or training.get("device", "auto"))
    model = DiscreteWMLite(ModelConfig.from_dict(config.get("model"))).to(device)
    model.train()
    stft_loss = MultiResolutionSTFTLoss(
        tuple(training.get("stft_sizes", [256, 128, 64]))
    ).to(device)
    weights = {
        "spectral": float(training.get("spectral_weight", 1.0)),
        "multiresolution": float(training.get("multiresolution_weight", 0.2)),
        "vq": float(training.get("vq_weight", 1.0)),
        "localization": float(training.get("localization_weight", 1.0)),
        "restoration": float(training.get("restoration_weight", 1.0)),
    }
    common_dataset = {
        "manifest_path": data["manifest"],
        "segment_seconds": float(data.get("segment_seconds", 1.0)),
        "sample_rate": model.config.sample_rate,
    }
    train_set = SpeechManifestDataset(split="train", **common_dataset)
    val_set = SpeechManifestDataset(split="val", **common_dataset)
    loader_args = {
        "batch_size": int(training.get("batch_size", 2)),
        "num_workers": int(training.get("num_workers", 0)),
        "pin_memory": device.type == "cuda",
    }
    train_loader = DataLoader(train_set, shuffle=True, **loader_args)
    val_loader = DataLoader(val_set, shuffle=False, **loader_args)
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=float(training.get("learning_rate", 2e-4)),
        betas=(0.9, 0.999),
        eps=1e-9,
    )
    output_dir = Path(training.get("output_dir", "results/model/stage1"))
    checkpoint_dir = Path(training.get("checkpoint_dir", "checkpoints"))
    logger = JsonlLogger(output_dir / "train.jsonl")
    total_steps = args.max_steps or int(training.get("steps", 1000))
    log_every = int(training.get("log_every", 10))
    eval_every = int(training.get("eval_every", 100))
    max_val_batches = int(training.get("max_val_batches", 10))
    best_loss = math.inf
    step = 0
    logger.log(event="start", device=str(device), train_samples=len(train_set), val_samples=len(val_set), total_steps=total_steps)
    while step < total_steps:
        for batch in train_loader:
            step += 1
            batch["waveform"] = batch["waveform"].to(device)
            optimizer.zero_grad(set_to_none=True)
            loss, metrics = stage1_batch(model, batch, stft_loss, weights, attack=True)
            if not torch.isfinite(loss):
                raise RuntimeError(f"Non-finite loss at step {step}: {loss}")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            if step % log_every == 0 or step == 1:
                logger.log(event="train", step=step, **float_metrics(metrics))
            if step % eval_every == 0 or step == total_steps:
                validation = evaluate(model, val_loader, device, stft_loss, weights, max_val_batches)
                logger.log(event="validation", step=step, **validation)
                save_checkpoint(
                    checkpoint_dir / "stage1_last.pt", model, stage=1, step=step,
                    manipulator_trained=False, metrics=validation,
                )
                if validation["loss"] < best_loss:
                    best_loss = validation["loss"]
                    save_checkpoint(
                        checkpoint_dir / "stage1.pt", model, stage=1, step=step,
                        manipulator_trained=False, metrics=validation,
                    )
            if step >= total_steps:
                break
    logger.log(event="finished", step=step, best_validation_loss=best_loss)


if __name__ == "__main__":
    main()
