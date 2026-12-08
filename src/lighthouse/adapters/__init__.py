from __future__ import annotations

from lighthouse.adapters.base import BaseWhiteBoxAdapter, GenerationOutput
from lighthouse.adapters.synthetic_adapter import SyntheticTestAdapter


def create_adapter(
    model_id: str,
    adapter_kind: str = "auto",
    device: str | None = None,
    revision: str = "main",
    seed: int = 42,
) -> BaseWhiteBoxAdapter:
    kind = adapter_kind.lower()
    if kind == "synthetic_test" or model_id.startswith("synthetic/"):
        return SyntheticTestAdapter(model_id=model_id, seed=seed)
    if kind == "auto":
        kind = "mlx" if ("mlx" in model_id.lower() or "4bit" in model_id.lower()) else "huggingface"
    if kind == "mlx":
        from lighthouse.adapters.mlx_adapter import MLXAdapter

        return MLXAdapter(model_id=model_id, revision=revision)
    if kind == "huggingface":
        from lighthouse.adapters.hf_adapter import HuggingFaceAdapter

        return HuggingFaceAdapter(model_id=model_id, device=device, revision=revision)
    raise ValueError(f"Unknown adapter kind: {adapter_kind}")


__all__ = ["BaseWhiteBoxAdapter", "GenerationOutput", "SyntheticTestAdapter", "create_adapter"]
