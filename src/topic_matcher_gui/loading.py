"""Helpers for robust SentenceTransformer model loading."""
from __future__ import annotations

import logging

import torch

logger = logging.getLogger(__name__)


def repair_position_ids_buffer(model: object) -> bool:
    """Reset a corrupted position_ids buffer when present."""
    transformer = _get_first_transformer_module(model)
    auto_model = getattr(transformer, "auto_model", None)
    embeddings = getattr(auto_model, "embeddings", None)
    config = getattr(auto_model, "config", None)
    position_ids = getattr(embeddings, "position_ids", None)
    max_position_embeddings = getattr(config, "max_position_embeddings", None)

    if position_ids is None or max_position_embeddings is None:
        return False

    expected = _build_expected_position_ids(
        max_position_embeddings=max_position_embeddings,
        template=position_ids,
    )
    if expected is None or torch.equal(position_ids, expected):
        return False

    old_max = _safe_tensor_max(position_ids)
    embeddings.register_buffer("position_ids", expected, persistent=False)
    logger.warning(
        "Repaired position_ids buffer after model load "
        "(shape=%s, previous_max=%s, max_position_embeddings=%s)",
        tuple(position_ids.shape),
        old_max,
        max_position_embeddings,
    )
    return True


def _get_first_transformer_module(model: object) -> object | None:
    try:
        return model[0]
    except Exception:
        return None


def _build_expected_position_ids(
    max_position_embeddings: int,
    template: torch.Tensor,
) -> torch.Tensor | None:
    dtype = template.dtype if template.dtype in (torch.int32, torch.int64) else torch.long
    base = torch.arange(
        max_position_embeddings,
        device=template.device,
        dtype=dtype,
    )

    if template.ndim == 1:
        return base
    if template.ndim == 2 and template.shape[0] == 1:
        return base.unsqueeze(0)
    return None


def _safe_tensor_max(value: torch.Tensor) -> int | str:
    try:
        return int(value.max().item())
    except Exception:
        return "unknown"
