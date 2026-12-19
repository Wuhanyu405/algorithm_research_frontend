"""Measure Decoder gradient agreement between reconstruction and token consistency."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from pathlib import Path

import torch
from torch.nn import functional as F
from torch.utils.data import DataLoader

from .checkpoint import load_checkpoint
from .data import SpeechManifestDataset
from .models.blocks import random_frame_mask
from .train_stage1 import differentiable_token_cycle, random_opposite_parity_tokens
from .training import isolated_random_seed, resolve_device


def gradient_relation(first_loss, second_loss, parameters):
    """Return gradient norms and cosine without writing parameter.grad fields."""
    parameters = tuple(parameter for parameter in parameters if parameter.requires_grad)
    if not parameters:
        raise ValueError("At least one trainable parameter is required")
    first = torch.autograd.grad(first_loss, parameters, retain_graph=True)
    second = torch.autograd.grad(second_loss, parameters)
    first_flat = torch.cat([gradient.reshape(-1) for gradient in first])
    second_flat = torch.cat([gradient.reshape(-1) for gradient in second])
    first_norm = first_flat.norm()
    second_norm = second_flat.norm()
    if not torch.isfinite(first_norm) or not torch.isfinite(second_norm):
        raise RuntimeError("Non-finite gradient norm")
    if first_norm.item() == 0.0 or second_norm.item() == 0.0:
        raise RuntimeError("Gradient relation is undefined for a zero gradient")
    cosine = torch.dot(first_flat, second_flat) / (first_norm * second_norm)
    return {
        "reconstruction_gradient_norm": float(first_norm.detach()),
        "consistency_gradient_norm": float(second_norm.detach()),
        "cosine_similarity": float(cosine.detach()),
    }


def _sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--manifest", default="data/libritts_60min/manifest.csv")
    parser.add_argument("--output", required=True)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--max-batches", type=int, default=3)
    parser.add_argument("--mask-ratio", type=float, default=0.3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    if args.batch_size <= 0 or args.max_batches <= 0:
        raise ValueError("batch-size and max-batches must be positive")
    if not 0.0 < args.mask_ratio < 1.0:
        raise ValueError("mask-ratio must be in (0, 1)")

    device = resolve_device(args.device)
    checkpoint = Path(args.checkpoint)
    model, metadata = load_checkpoint(checkpoint, device)
    model.eval()
    result = {
        "scope": "read_only_decoder_gradient_relation",
        "checkpoint": str(checkpoint),
        "checkpoint_step": metadata.get("step"),
        "checkpoint_sha256": _sha256(checkpoint),
        "manifest": args.manifest,
        "seed": args.seed,
        "batch_size": args.batch_size,
        "max_batches_per_split": args.max_batches,
        "mask_ratio": args.mask_ratio,
        "replacement_rule": "nearest_opposite_parity_for_every_masked_token",
        "consistency_objective": "frozen_encoder_grouped_parity_soft_vq",
        "model_updated": False,
        "checkpoint_saved": False,
        "splits": {},
    }

    for split in ("train", "val"):
        dataset = SpeechManifestDataset(
            args.manifest,
            split=split,
            segment_seconds=1.0,
            sample_rate=model.config.sample_rate,
            random_crop=False,
        )
        loader = DataLoader(
            dataset, batch_size=args.batch_size, shuffle=False, num_workers=0
        )
        records = []
        for batch_index, batch in enumerate(loader):
            if batch_index >= args.max_batches:
                break
            waveform = batch["waveform"].to(device)
            log_magnitude, _ = model.stft(waveform)
            encoded = model.encode(log_magnitude)
            token_ids = encoded["indices"]
            with isolated_random_seed(args.seed + batch_index, device):
                mask = random_frame_mask(
                    waveform.shape[0], token_ids.shape[1], args.mask_ratio, device
                )
                changed_tokens, flipped = random_opposite_parity_tokens(
                    model, token_ids, mask, 1.0
                )
            if not torch.equal(flipped, mask):
                raise RuntimeError("Every masked token should be replaced")
            token_vectors = model.quantizer.embedding(changed_tokens)
            reconstructed = model.decode_tokens(
                changed_tokens, log_magnitude, mask, token_vectors
            )
            reconstruction_loss = F.l1_loss(
                reconstructed[mask], log_magnitude[mask]
            )
            consistency_loss, consistency_accuracy = differentiable_token_cycle(
                model,
                reconstructed,
                changed_tokens,
                mask,
                temperature=1.0,
                freeze_encoder=True,
                objective="parity",
            )
            relation = gradient_relation(
                reconstruction_loss, consistency_loss, model.decoder.parameters()
            )
            records.append(
                {
                    "batch_index": batch_index,
                    "masked_token_count": int(mask.sum()),
                    "reconstruction_loss": float(reconstruction_loss.detach()),
                    "consistency_loss": float(consistency_loss.detach()),
                    "consistency_accuracy": float(consistency_accuracy.detach()),
                    **relation,
                }
            )
            print(json.dumps({"split": split, **records[-1]}), flush=True)

        if not records:
            raise RuntimeError(f"No batches evaluated for split={split}")
        cosines = [record["cosine_similarity"] for record in records]
        summary = {
            "batch_count": len(records),
            "masked_token_count": sum(record["masked_token_count"] for record in records),
            "mean_reconstruction_loss": statistics.mean(
                record["reconstruction_loss"] for record in records
            ),
            "mean_consistency_loss": statistics.mean(
                record["consistency_loss"] for record in records
            ),
            "mean_consistency_accuracy": statistics.mean(
                record["consistency_accuracy"] for record in records
            ),
            "mean_cosine_similarity": statistics.mean(cosines),
            "median_cosine_similarity": statistics.median(cosines),
            "min_cosine_similarity": min(cosines),
            "max_cosine_similarity": max(cosines),
            "negative_cosine_batch_count": sum(value < 0.0 for value in cosines),
            "negative_cosine_batch_fraction": sum(value < 0.0 for value in cosines) / len(cosines),
            "batches": records,
        }
        summary["consistent_direction"] = (
            summary["mean_cosine_similarity"] > 0.0
            and summary["negative_cosine_batch_count"] == 0
        )
        result["splits"][split] = summary

    result["consistency_training_recommended"] = all(
        summary["consistent_direction"] for summary in result["splits"].values()
    )
    result["decision_rule"] = (
        "Recommend training only when train and val both have positive mean cosine "
        "and no negative-cosine batch"
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "train": {key: value for key, value in result["splits"]["train"].items() if key != "batches"},
        "val": {key: value for key, value in result["splits"]["val"].items() if key != "batches"},
        "consistency_training_recommended": result["consistency_training_recommended"],
        "output": str(output),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
