"""Checkpoint serialization with model configuration and training provenance."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import torch

from .config import ModelConfig
from .models.model import DiscreteWMLite


def save_checkpoint(
    path: str | Path,
    model: DiscreteWMLite,
    *,
    stage: int,
    step: int,
    manipulator_trained: bool,
    metrics: dict[str, Any] | None = None,
) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "format_version": 1,
        "model_config": model.config.to_dict(),
        "model_state": model.state_dict(),
        "stage": stage,
        "step": step,
        "manipulator_trained": manipulator_trained,
        "metrics": metrics or {},
    }
    torch.save(payload, path)
    return path


def load_checkpoint(
    path: str | Path,
    device: torch.device | str = "cpu",
) -> tuple[DiscreteWMLite, dict[str, Any]]:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Model checkpoint not found: {path}")
    try:
        payload = torch.load(path, map_location="cpu", weights_only=True)
    except Exception as exc:
        raise ValueError(f"Cannot load checkpoint {path}: {exc}") from exc
    required = {"model_config", "model_state", "stage", "manipulator_trained"}
    missing = required - set(payload)
    if missing:
        raise ValueError(f"Invalid checkpoint; missing keys: {sorted(missing)}")
    model = DiscreteWMLite(ModelConfig.from_dict(payload["model_config"]))
    try:
        model.load_state_dict(payload["model_state"], strict=True)
    except Exception as exc:
        raise ValueError(f"Checkpoint parameters do not match the model: {exc}") from exc
    model.to(device).eval()
    return model, payload
