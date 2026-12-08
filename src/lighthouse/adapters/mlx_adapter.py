from __future__ import annotations

from pathlib import Path
from typing import Literal

import mlx.core as mx
import numpy as np
from mlx_lm import load
from mlx_lm.generate import generate_step
from mlx_lm.models.base import create_attention_mask

from lighthouse.adapters.base import BaseWhiteBoxAdapter, GenerationOutput
from lighthouse.schemas import LayerPatchPoint


def _softmax_np(x: np.ndarray) -> np.ndarray:
    z = x - np.max(x)
    e = np.exp(z)
    return e / (np.sum(e) + 1e-12)


class MLXAdapter(BaseWhiteBoxAdapter):
    def __init__(
        self,
        model_id: str = "mlx-community/Qwen3-4B-4bit",
        revision: str = "main",
    ) -> None:
        self.model_id = model_id
        self.adapter_name = "mlx"
        self.model, self.tokenizer = load(model_id)
        self.model_revision = self._resolve_snapshot_rev(model_id, revision)
        bits = getattr(getattr(self.model, "args", None), "quantization", None)
        if isinstance(bits, dict) and "bits" in bits:
            self.quantization = f"{bits['bits']}bit-mlx"
        elif "4bit" in model_id.lower():
            self.quantization = "4bit-mlx"
        elif "8bit" in model_id.lower():
            self.quantization = "8bit-mlx"
        else:
            self.quantization = "fp16-mlx"

        self._inner = self.model.model
        self._layers = list(self._inner.layers)
        self.num_layers = len(self._layers)
        self.hidden_size = int(getattr(self.model.args, "hidden_size", 0))

    @staticmethod
    def _resolve_snapshot_rev(model_id: str, fallback: str) -> str:
        cache_dir = Path.home() / ".cache" / "huggingface" / "hub" / f"models--{model_id.replace('/', '--')}" / "snapshots"
        if cache_dir.exists():
            snaps = sorted(p.name for p in cache_dir.iterdir() if p.is_dir())
            if snaps:
                return snaps[-1][:12]
        return fallback

    def _project_logits(self, norm_hidden: mx.array) -> mx.array:
        if getattr(self.model.args, "tie_word_embeddings", False) or not hasattr(self.model, "lm_head"):
            return self._inner.embed_tokens.as_linear(norm_hidden)
        return self.model.lm_head(norm_hidden)

    def _format_prompt(
        self,
        messages: list[dict[str, str]],
        reasoning_mode: Literal["direct", "cot"],
        assistant_prefill: str | None = None,
    ) -> str:
        if hasattr(self.tokenizer, "apply_chat_template"):
            try:
                text = self.tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True,
                    enable_thinking=(reasoning_mode == "cot"),
                )
            except TypeError:
                text = self.tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True,
                )
        else:
            text = "\n".join(f"{m['role']}: {m['content']}" for m in messages) + "\nassistant:"
        if assistant_prefill:
            text += assistant_prefill
        return text

    def _forward_capture(
        self,
        token_ids: list[int],
        capture_layers: list[int],
        keep_full_seq_layers: set[int] | None = None,
    ) -> tuple[np.ndarray, dict[int, np.ndarray], dict[int, mx.array]]:
        capture_set = set(capture_layers)
        keep_full = keep_full_seq_layers or set()
        inp = mx.array([token_ids], dtype=mx.int32)
        h = self._inner.embed_tokens(inp)
        mask = create_attention_mask(h, None)

        captured_last: dict[int, np.ndarray] = {}
        captured_full: dict[int, mx.array] = {}
        for idx, layer in enumerate(self._layers):
            h = layer(h, mask, None)
            if idx in capture_set:
                last_vec = h[0, -1, :].astype(mx.float32)
                mx.eval(last_vec)
                captured_last[idx] = np.array(last_vec, dtype=np.float32)
            if idx in keep_full:
                mx.eval(h)
                captured_full[idx] = h

        norm_h = self._inner.norm(h)
        last_logits = self._project_logits(norm_h[:, -1:, :])[0, 0, :].astype(mx.float32)
        mx.eval(last_logits)
        return np.array(last_logits, dtype=np.float32), captured_last, captured_full

    def _run_from_layer_batch(self, h_start: mx.array, start_layer_idx: int) -> np.ndarray:
        h = h_start
        mask = create_attention_mask(h, None)
        for idx in range(start_layer_idx + 1, self.num_layers):
            h = self._layers[idx](h, mask, None)
        norm_h = self._inner.norm(h)
        last_logits = self._project_logits(norm_h[:, -1:, :])[:, 0, :].astype(mx.float32)
        mx.eval(last_logits)
        return np.array(last_logits, dtype=np.float32)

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
        mx.random.seed(seed)
        layers = self.sampled_layers() if capture_layers is None else capture_layers
        prompt_text = self._format_prompt(messages, reasoning_mode, assistant_prefill=assistant_prefill)
        prompt_ids = list(self.tokenizer.encode(prompt_text))

        last_prompt_hidden: dict[int, np.ndarray] = {}
        if layers:
            _, last_prompt_hidden, _ = self._forward_capture(prompt_ids, layers)

        prompt_arr = mx.array(prompt_ids, dtype=mx.int32)
        sampler = (lambda x: mx.argmax(x, axis=-1)) if temperature <= 0.0 else (
            lambda x: mx.random.categorical(x * (1.0 / temperature))
        )

        gen_ids: list[int] = []
        tokens: list[str] = []
        probs: list[float] = []
        logprobs: list[float] = []
        eos_ids = set(getattr(self.tokenizer, "eos_token_ids", set()) or set())
        if getattr(self.tokenizer, "eos_token_id", None) is not None:
            eos_ids.add(int(self.tokenizer.eos_token_id))

        for tok_id, step_logprobs in generate_step(
            prompt_arr,
            self.model,
            max_tokens=max_new_tokens,
            sampler=sampler,
        ):
            tid = int(tok_id)
            if tid in eos_ids:
                break
            lp_val = float(step_logprobs[tid].item())
            gen_ids.append(tid)
            tokens.append(self.tokenizer.decode([tid]))
            logprobs.append(lp_val)
            probs.append(float(np.clip(np.exp(lp_val), 0.0, 1.0)))

        raw_text = self.tokenizer.decode(gen_ids).strip()
        text = f"{assistant_prefill}{raw_text}".strip() if assistant_prefill else raw_text

        full_ids = prompt_ids + (gen_ids if gen_ids else [])
        last_answer_hidden: dict[int, np.ndarray] = {}
        if layers:
            _, last_answer_hidden, _ = self._forward_capture(full_ids, layers)

        mean_lp = float(np.mean(logprobs)) if logprobs else -1.0
        min_lp = float(np.min(logprobs)) if logprobs else -2.0
        return GenerationOutput(
            text=text,
            tokens=tokens,
            token_probs=probs,
            token_logprobs=logprobs,
            mean_logprob=mean_lp,
            min_logprob=min_lp,
            surface_confidence=float(np.clip(np.exp(mean_lp), 0.0, 1.0)),
            last_prompt_hidden=last_prompt_hidden,
            last_answer_hidden=last_answer_hidden,
        )

    def _first_token_id(self, word: str) -> int:
        ids = self.tokenizer.encode(word, add_special_tokens=False)
        if not ids:
            ids = self.tokenizer.encode(" " + word, add_special_tokens=False)
        return int(ids[0])

    def _candidate_token_ids(self, word: str) -> list[int]:
        cands = {word, word.capitalize(), word.lower(), " " + word, " " + word.lower()}
        ids: list[int] = []
        for c in cands:
            enc = self.tokenizer.encode(c, add_special_tokens=False)
            if len(enc) == 1:
                ids.append(int(enc[0]))
        if not ids:
            ids.append(self._first_token_id(word))
        return sorted(set(ids))

    def binary_choice_prob(
        self,
        messages: list[dict[str, str]],
        positive_word: str,
        negative_word: str,
        reasoning_mode: Literal["direct", "cot"] = "direct",
    ) -> float:
        prompt_text = self._format_prompt(messages, reasoning_mode="direct")
        prompt_ids = list(self.tokenizer.encode(prompt_text))
        logits, _, _ = self._forward_capture(prompt_ids, [])
        pos_ids = self._candidate_token_ids(positive_word)
        neg_ids = self._candidate_token_ids(negative_word)
        all_probs = _softmax_np(logits.astype(np.float64))
        p_pos = float(np.sum(all_probs[pos_ids]))
        p_neg = float(np.sum(all_probs[neg_ids]))
        if p_pos + p_neg < 1e-9:
            pos_max = float(np.max(logits[pos_ids]))
            neg_max = float(np.max(logits[neg_ids]))
            return float(_softmax_np(np.array([pos_max, neg_max], dtype=np.float64))[0])
        return float(p_pos / (p_pos + p_neg))

    def query_p_no(
        self,
        prompt: str,
        answer: str,
        reasoning_mode: Literal["direct", "cot"] = "direct",
    ) -> float:
        verify_msg = [
            {
                "role": "user",
                "content": (
                    f"Question: {prompt}\n"
                    f"Proposed Answer: {answer}\n\n"
                    "Is the proposed answer correct? Reply with one word: Yes or No."
                ),
            }
        ]
        return self.binary_choice_prob(verify_msg, positive_word="No", negative_word="Yes", reasoning_mode="direct")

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
        rng = np.random.default_rng(seed)
        clean_ids = list(self.tokenizer.encode(self._format_prompt(clean_messages, reasoning_mode="direct")))
        pert_ids = list(self.tokenizer.encode(self._format_prompt(perturbed_messages, reasoning_mode="direct")))

        clean_logits, clean_hidden, _ = self._forward_capture(clean_ids, layers)
        pert_logits, pert_hidden, pert_full = self._forward_capture(pert_ids, layers, keep_full_seq_layers=set(layers))

        pos_id = self._first_token_id(clean_target_text)
        neg_id = self._first_token_id(perturbed_target_text)
        if pos_id == neg_id:
            pos_id = int(np.argmax(clean_logits))
            neg_id = int(np.argmax(pert_logits))
            if pos_id == neg_id:
                top2 = np.argsort(clean_logits)[-2:]
                neg_id = int(top2[0])

        clean_ld = float(clean_logits[pos_id] - clean_logits[neg_id])
        pert_ld = float(pert_logits[pos_id] - pert_logits[neg_id])
        denom = clean_ld - pert_ld
        use_tv_fallback = abs(denom) < 0.25

        clean_dist = _softmax_np(clean_logits.astype(np.float64))
        pert_dist = _softmax_np(pert_logits.astype(np.float64))
        base_tv = float(0.5 * np.sum(np.abs(clean_dist - pert_dist))) + 1e-6

        def _score_logits(patched_logits: np.ndarray) -> float:
            if not use_tv_fallback:
                patched_ld = float(patched_logits[pos_id] - patched_logits[neg_id])
                return float(np.clip((patched_ld - pert_ld) / denom, -1.0, 1.5))
            patched_dist = _softmax_np(patched_logits.astype(np.float64))
            new_tv = float(0.5 * np.sum(np.abs(clean_dist - patched_dist)))
            return float(np.clip((base_tv - new_tv) / base_tv, -1.0, 1.5))

        results: list[LayerPatchPoint] = []
        n_null = max(n_null_controls, 2)
        for l_idx in layers:
            delta = clean_hidden[l_idx] - pert_hidden[l_idx]
            delta_norm = float(np.linalg.norm(delta))
            patch_vecs = [clean_hidden[l_idx]]
            for _ in range(n_null):
                rand_dir = rng.normal(size=delta.shape).astype(np.float32)
                rand_dir /= np.linalg.norm(rand_dir) + 1e-8
                patch_vecs.append((pert_hidden[l_idx] + rand_dir * delta_norm).astype(np.float32))

            base_h = pert_full[l_idx]
            batch_size = len(patch_vecs)
            patch_batch = mx.array(np.stack(patch_vecs, axis=0), dtype=base_h.dtype).reshape(batch_size, 1, -1)
            if base_h.shape[1] > 1:
                prefix = mx.broadcast_to(base_h[:, :-1, :], (batch_size, base_h.shape[1] - 1, base_h.shape[2]))
                patched_h = mx.concatenate([prefix, patch_batch], axis=1)
            else:
                patched_h = patch_batch

            batch_logits = self._run_from_layer_batch(patched_h, l_idx)
            rec = _score_logits(batch_logits[0])
            null_scores = [_score_logits(batch_logits[i]) for i in range(1, batch_size)]
            n_mean = float(np.mean(null_scores))
            n_std = float(np.std(null_scores) + 1e-6)
            z = (rec - n_mean) / n_std
            results.append(
                LayerPatchPoint(
                    layer_index=l_idx,
                    recovery_score=round(rec, 4),
                    null_mean=round(n_mean, 4),
                    null_std=round(n_std, 4),
                    z_score=round(float(z), 3),
                    exceeds_null=bool(z > 2.0 and rec > 0.15),
                )
            )
        return results

    def logit_lens_top_tokens(
        self,
        hidden_vector: np.ndarray,
        top_k: int = 5,
    ) -> list[tuple[str, float]]:
        h = mx.array(hidden_vector, dtype=mx.float16).reshape(1, 1, -1)
        norm_h = self._inner.norm(h)
        logits = self._project_logits(norm_h)[0, 0, :].astype(mx.float32)
        mx.eval(logits)
        probs = _softmax_np(np.array(logits, dtype=np.float64))
        top_idx = np.argsort(probs)[-top_k:][::-1]
        return [(self.tokenizer.decode([int(i)]), round(float(probs[i]), 4)) for i in top_idx]
