"""LLM inference service.

Encapsulates prompt -> token generation -> SQL extraction.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Optional

from app.ml.model_loader import get_model

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LLMGenerationResult:
    sql: str
    generation_time_ms: int


class LLMInferenceService:
    """Generate SQL using the configured LLM (CodeLlama + LoRA)."""

    def __init__(self, model=None):
        self._model = model or get_model()

    def generate_sql(
        self,
        *,
        prompt: str,
        max_tokens: int,
        temperature: float,
        top_p: float,
    ) -> LLMGenerationResult:
        start = time.time()
        sql_text = self._model.generate(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )
        elapsed_ms = int((time.time() - start) * 1000)
        return LLMGenerationResult(sql=sql_text, generation_time_ms=elapsed_ms)
