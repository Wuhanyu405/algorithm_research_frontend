"""Vector quantizer with straight-through gradients and usage diagnostics."""

from __future__ import annotations

import torch
from torch import Tensor, nn
from torch.nn import functional as F


class VectorQuantizer(nn.Module):
    def __init__(self, num_codes: int = 128, codebook_dim: int = 32):
        super().__init__()
        self.num_codes = num_codes
        self.codebook_dim = codebook_dim
        self.embedding = nn.Embedding(num_codes, codebook_dim)
        nn.init.uniform_(self.embedding.weight, -1.0 / num_codes, 1.0 / num_codes)

    def nearest(self, inputs: Tensor) -> Tensor:
        if inputs.shape[-1] != self.codebook_dim:
            raise ValueError("Incorrect codebook feature dimension")
        flat = inputs.reshape(-1, self.codebook_dim)
        distances = (
            flat.square().sum(dim=1, keepdim=True)
            - 2.0 * flat @ self.embedding.weight.t()
            + self.embedding.weight.square().sum(dim=1).unsqueeze(0)
        )
        return distances.argmin(dim=1).reshape(*inputs.shape[:-1])

    def forward(self, inputs: Tensor) -> dict[str, Tensor]:
        indices = self.nearest(inputs)
        quantized = self.embedding(indices)
        codebook_loss = F.mse_loss(quantized, inputs.detach())
        commitment_loss = F.mse_loss(inputs, quantized.detach())
        straight_through = inputs + (quantized - inputs).detach()
        flat_indices = indices.reshape(-1)
        one_hot = F.one_hot(flat_indices, self.num_codes).float()
        probabilities = one_hot.mean(dim=0)
        perplexity = torch.exp(-(probabilities * (probabilities + 1e-10).log()).sum())
        return {
            "quantized": straight_through,
            "indices": indices,
            "codebook_loss": codebook_loss,
            "commitment_loss": commitment_loss,
            "perplexity": perplexity,
            "usage": (one_hot.sum(dim=0) > 0).float().mean(),
        }

    def nearest_with_parity(self, token_ids: Tensor, parity: int) -> Tensor:
        """Documented stage-1 fallback: nearest code vector with requested parity."""
        if parity not in (0, 1):
            raise ValueError("parity must be 0 or 1")
        candidates = torch.arange(
            parity, self.num_codes, 2, device=token_ids.device
        )
        vectors = self.embedding(token_ids)
        candidate_vectors = self.embedding(candidates)
        distances = (vectors.unsqueeze(-2) - candidate_vectors).square().sum(dim=-1)
        chosen = distances.argmin(dim=-1)
        return candidates[chosen]
