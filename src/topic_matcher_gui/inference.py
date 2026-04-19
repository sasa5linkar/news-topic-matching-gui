"""Local-model inference for the desktop GUI."""
from __future__ import annotations

from dataclasses import dataclass
import logging
from pathlib import Path
import sys
from typing import Sequence

import numpy as np
from sentence_transformers import SentenceTransformer

from topic_matcher_gui.loading import repair_position_ids_buffer
from topic_matcher_gui.topics import TOPICS

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ModelInfo:
    name: str
    path: Path
    trust_remote_code: bool


@dataclass(frozen=True)
class Prediction:
    rank: int
    topic: str
    score: float


def get_runtime_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


def get_models_dir() -> Path:
    return get_runtime_root() / "models"


def discover_models(models_dir: Path | None = None) -> list[ModelInfo]:
    root = models_dir or get_models_dir()
    if not root.exists():
        return []

    discovered: list[ModelInfo] = []
    for child in sorted(root.iterdir(), key=lambda item: item.name.lower()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        if not (child / "modules.json").exists():
            continue
        trust_remote_code = any(
            (child / file_name).exists()
            for file_name in ("configuration.py", "modeling.py")
        )
        discovered.append(
            ModelInfo(
                name=child.name,
                path=child,
                trust_remote_code=trust_remote_code,
            )
        )
    return discovered


class LocalTopicRanker:
    def __init__(
        self,
        topics: Sequence[str] = TOPICS,
        device: str | None = None,
    ) -> None:
        self._topics = list(topics)
        self._device = device
        self._current_model: ModelInfo | None = None
        self._encoder: SentenceTransformer | None = None
        self._topic_embeddings: np.ndarray | None = None

    def available_models(self) -> list[ModelInfo]:
        return discover_models()

    def predict(
        self,
        model_name: str,
        text: str,
        top_k: int = 5,
    ) -> list[Prediction]:
        normalized_text = text.strip()
        if not normalized_text:
            raise ValueError("Enter article text before running prediction.")

        model = self._resolve_model(model_name)
        self._ensure_model_loaded(model)

        assert self._encoder is not None
        assert self._topic_embeddings is not None

        text_embedding = self._encode([normalized_text])[0]
        scores = np.dot(text_embedding, self._topic_embeddings.T)
        max_results = min(top_k, len(self._topics))
        top_indices = np.argsort(-scores)[:max_results]
        return [
            Prediction(rank=rank, topic=self._topics[index], score=float(scores[index]))
            for rank, index in enumerate(top_indices, start=1)
        ]

    def _resolve_model(self, model_name: str) -> ModelInfo:
        if not model_name:
            raise ValueError("Select a model before running prediction.")

        for model in self.available_models():
            if model.name == model_name:
                return model
        raise FileNotFoundError(
            f"Model '{model_name}' was not found under {get_models_dir()}."
        )

    def _ensure_model_loaded(self, model: ModelInfo) -> None:
        if self._current_model and self._current_model.path == model.path:
            return

        logger.info("Loading model from %s", model.path)
        self._encoder = SentenceTransformer(
            str(model.path),
            device=self._device,
            trust_remote_code=model.trust_remote_code,
            local_files_only=True,
        )
        repair_position_ids_buffer(self._encoder)
        self._topic_embeddings = self._encode(self._topics)
        self._current_model = model

    def _encode(self, texts: Sequence[str]) -> np.ndarray:
        if self._encoder is None:
            raise RuntimeError("No model is currently loaded.")
        return self._encoder.encode(
            list(texts),
            batch_size=32,
            show_progress_bar=False,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
