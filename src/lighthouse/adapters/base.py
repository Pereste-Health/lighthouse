from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from lighthouse.schemas import LayerPatchPoint


@dataclass
class GenerationOutput:
    text: str
    tokens: list[str]
    token_probs: list[float]
    token_logprobs: list[float]
    mean_logprob: float
    min_logprob: float
    surface_confidence: float
    last_prompt_hidden: dict[int, np.ndarray] = field(default_factory=dict)
    last_answer_hidden: dict[int, np.ndarray] = field(default_factory=dict)


class BaseWhiteBoxAdapter(ABC):
    model_id: str
    model_revision: str
    adapter_name: Literal["huggingface", "mlx", "synthetic_test"]
    quantization: str
    num_layers: int
    hidden_size: int

    def sampled_layers(self, max_layers: int = 12) -> list[int]:
        if self.num_layers <= max_layers:
            return list(range(self.num_layers))
        idx = np.linspace(0, self.num_layers - 1, max_layers, dtype=int)
        return sorted({int(i) for i in idx})

    @abstractmethod
    def generate_with_cache(
        self,
        messages: list[dict[str, str]],
        reasoning_mode: Literal["direct", "cot"] = "direct",
        max_new_tokens: int = 96,
        temperature: float = 0.0,
        seed: int = 42,
        capture_layers: list[int] | None = None,
        assistant_prefill: str | None = None,
    ) -> GenerationOutput:
        raise NotImplementedError

    @abstractmethod
    def query_p_no(
        self,
        prompt: str,
        answer: str,
        reasoning_mode: Literal["direct", "cot"] = "direct",
    ) -> float:
        raise NotImplementedError

    @abstractmethod
    def residual_patch_sweep(
        self,
        clean_messages: list[dict[str, str]],
        perturbed_messages: list[dict[str, str]],
        clean_target_text: str,
        perturbed_target_text: str,
        layers: list[int],
        n_null_controls: int = 8,
        seed: int = 42,
        reasoning_mode: Literal["direct", "cot"] = "direct",
    ) -> list[LayerPatchPoint]:
        raise NotImplementedError

    @abstractmethod
    def logit_lens_top_tokens(
        self,
        hidden_vector: np.ndarray,
        top_k: int = 5,
    ) -> list[tuple[str, float]]:
        raise NotImplementedError

    @abstractmethod
    def binary_choice_prob(
        self,
        messages: list[dict[str, str]],
        positive_word: str,
        negative_word: str,
        reasoning_mode: Literal["direct", "cot"] = "direct",
    ) -> float:
        raise NotImplementedError
