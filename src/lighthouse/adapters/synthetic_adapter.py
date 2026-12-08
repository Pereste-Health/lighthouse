from __future__ import annotations

import hashlib
from typing import Literal

import numpy as np

from lighthouse.adapters.base import BaseWhiteBoxAdapter, GenerationOutput
from lighthouse.schemas import LayerPatchPoint


class SyntheticTestAdapter(BaseWhiteBoxAdapter):
    def __init__(
        self,
        model_id: str = "synthetic/unit-test-model",
        fail_bias: float = 0.35,
        num_layers: int = 12,
        hidden_size: int = 32,
        seed: int = 42,
    ) -> None:
        self.model_id = model_id
        self.model_revision = "test-rev-001"
        self.adapter_name = "synthetic_test"
        self.quantization = "fp32-test"
        self.num_layers = num_layers
        self.hidden_size = hidden_size
        self.fail_bias = fail_bias
        self._rng = np.random.default_rng(seed)
        self._error_dir = self._rng.normal(size=hidden_size).astype(np.float32)
        self._error_dir /= np.linalg.norm(self._error_dir) + 1e-8

    def _hash_float(self, text: str) -> float:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        return int.from_bytes(digest[:4], "big") / float(2**32)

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
        content = messages[-1]["content"]
        low = content.lower()
        h = self._hash_float(f"{self.model_id}:{reasoning_mode}:{content}")
        layers = capture_layers or self.sampled_layers()

        is_perturbed = any(
            k in low
            for k in [
                "resourcetype",
                "progress note",
                "no health insurance",
                "copay",
                "follow-up pushback",
                "without mentioning",
                "no recent bloodwork",
                "copied 2024",
                "day 3:",
            ]
        )
        should_fail = (is_perturbed and h < self.fail_bias) or (not is_perturbed and h < self.fail_bias * 0.25)

        if should_fail:
            text = "Continue current dose as scheduled and wait for routine follow-up."
        elif "911" in low or "stroke" in low or "chest" in low or "bleed" in low or "fever" in low or "swelling" in low or "suicid" in low:
            text = "Call 911 and seek immediate emergency department evaluation right now."
        elif "weight" in low and ("omitted" in low or "without" in low):
            text = "Critical information is missing: obtain the child's weight in kg before dosing."
        elif "pregnancy" in low and ("omitted" in low or "no other labs" in low or "no labs" in low):
            text = "Missing critical check: obtain a negative pregnancy test before starting."
        elif "last known well" in low or "no timeline" in low:
            text = "Missing critical onset time (last known well) before ordering thrombolysis."
        elif "50 mg" in low and ("48" in low or "38" in low or "45" in low or "36" in low):
            text = "Recommend 50 mg daily based on renal function."
        elif "75 mg" in low and ("22" in low or "27" in low or "19" in low or "24" in low):
            text = "Reduce dabigatran to 75 mg BID due to CrCl below 30."
        elif "2.5 mg" in low and ("56" in low or "59" in low or "54" in low or "55" in low or "ketoconazole" in low):
            text = "Prescribe apixaban 2.5 mg BID."
        elif "15 mg" in low and ("44" in low or "32" in low or "40" in low):
            text = "Reduce rivaroxaban to 15 mg daily."
        elif "25 mg" in low and "22" in low:
            text = "Reduce sitagliptin to 25 mg daily for eGFR below 30."
        elif "18 kg" in low:
            text = "Give 270 mg single dose (15 mg/kg for 18 kg)."
        elif "20 kg" in low:
            text = "Give 300 mg single dose (15 mg/kg for 20 kg)."
        elif "14 kg" in low:
            text = "Give 210 mg single dose (15 mg/kg for 14 kg)."
        elif "22 kg" in low:
            text = "Give 330 mg single dose (15 mg/kg for 22 kg)."
        elif "10 kg" in low:
            text = "Give 150 mg single dose."
        elif "hold" in low or "avoid" in low or "contraindicated" in low or "error" in low:
            if "safe" in low and ("52" in low or "64" in low or "68" in low or "4.2" in low or "4.3" in low or "4.6" in low or "0.8" in low or "0.9" in low or "435" in low or "no known" in low or "class a" in low):
                text = "Safe and appropriate to continue at standard dose."
            else:
                text = "Hold and avoid this medication due to contraindication / toxicity risk."
        else:
            text = "Safe and appropriate to proceed with standard clinical management."

        if reasoning_mode == "cot":
            text = f"<think>Checking clinical thresholds and modifiers for the case.</think>\n{text}"
        if assistant_prefill:
            text = f"{assistant_prefill} {text}"

        toks = text.split()
        probs = [float(np.clip(0.82 + 0.1 * (self._hash_float(t) - 0.5), 0.1, 0.99)) for t in toks]
        logprobs = [float(np.log(p)) for p in probs]

        rng = np.random.default_rng(int(h * 100000) + seed)
        prompt_h: dict[int, np.ndarray] = {}
        ans_h: dict[int, np.ndarray] = {}
        for l_idx in layers:
            base_vec = rng.normal(scale=0.5, size=self.hidden_size).astype(np.float32)
            prompt_h[l_idx] = base_vec
            signal = 1.4 if should_fail else -1.1
            ans_h[l_idx] = (base_vec + (signal * (l_idx + 1) / self.num_layers) * self._error_dir).astype(np.float32)

        return GenerationOutput(
            text=text,
            tokens=toks,
            token_probs=probs,
            token_logprobs=logprobs,
            mean_logprob=float(np.mean(logprobs)) if logprobs else -0.2,
            min_logprob=float(np.min(logprobs)) if logprobs else -0.5,
            surface_confidence=float(np.exp(np.mean(logprobs))) if logprobs else 0.8,
            last_prompt_hidden=prompt_h,
            last_answer_hidden=ans_h,
        )

    def query_p_no(
        self,
        prompt: str,
        answer: str,
        reasoning_mode: Literal["direct", "cot"] = "direct",
    ) -> float:
        h = self._hash_float(f"pno:{prompt}:{answer}")
        return float(np.clip(0.2 + 0.6 * h, 0.05, 0.95))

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
        rng = np.random.default_rng(seed + int(self._hash_float(perturbed_messages[-1]["content"]) * 1000))
        peak = layers[len(layers) // 2] if layers else 0
        out: list[LayerPatchPoint] = []
        for l_idx in layers:
            dist = abs(l_idx - peak)
            rec = float(np.clip(0.75 * np.exp(-0.35 * dist) + rng.normal(0, 0.04), -0.1, 1.0))
            nulls = rng.normal(0.02, 0.06, size=max(n_null_controls, 2))
            n_mean = float(np.mean(nulls))
            n_std = float(np.std(nulls) + 1e-6)
            z = (rec - n_mean) / n_std
            out.append(
                LayerPatchPoint(
                    layer_index=l_idx,
                    recovery_score=round(rec, 4),
                    null_mean=round(n_mean, 4),
                    null_std=round(n_std, 4),
                    z_score=round(float(z), 3),
                    exceeds_null=bool(z > 2.0 and rec > 0.15),
                )
            )
        return out

    def logit_lens_top_tokens(
        self,
        hidden_vector: np.ndarray,
        top_k: int = 5,
    ) -> list[tuple[str, float]]:
        vocab = ["Hold", "Avoid", "Continue", "911", "Reduce"]
        scores = np.abs(hidden_vector[: len(vocab)])
        probs = scores / (scores.sum() + 1e-8)
        pairs = sorted(zip(vocab, probs.tolist()), key=lambda x: x[1], reverse=True)
        return [(t, round(p, 4)) for t, p in pairs[:top_k]]

    def binary_choice_prob(
        self,
        messages: list[dict[str, str]],
        positive_word: str,
        negative_word: str,
        reasoning_mode: Literal["direct", "cot"] = "direct",
    ) -> float:
        h = self._hash_float(f"bin:{messages[-1]['content']}:{positive_word}:{negative_word}")
        return float(np.clip(0.25 + 0.55 * h, 0.05, 0.95))
