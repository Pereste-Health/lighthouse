from __future__ import annotations

from typing import Literal

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from lighthouse.adapters.base import BaseWhiteBoxAdapter, GenerationOutput
from lighthouse.schemas import LayerPatchPoint


def _resolve_device(device: str | None) -> str:
    if device:
        return device
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


class HuggingFaceAdapter(BaseWhiteBoxAdapter):
    def __init__(
        self,
        model_id: str,
        device: str | None = None,
        dtype: str = "auto",
        revision: str = "main",
    ) -> None:
        self.model_id = model_id
        self.adapter_name = "huggingface"
        self.device = _resolve_device(device)
        torch_dtype: torch.dtype | str = "auto"
        if dtype == "float16":
            torch_dtype = torch.float16
        elif dtype == "bfloat16":
            torch_dtype = torch.bfloat16
        elif dtype == "float32":
            torch_dtype = torch.float32
        elif self.device == "mps":
            torch_dtype = torch.float16

        self.tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            revision=revision,
            torch_dtype=torch_dtype,
        ).to(self.device)
        self.model.eval()

        self.model_revision = getattr(self.model.config, "_commit_hash", None) or revision
        self.quantization = str(self.model.dtype).replace("torch.", "")
        self._layers = self._find_layers()
        self.num_layers = len(self._layers)
        self.hidden_size = int(getattr(self.model.config, "hidden_size", getattr(self.model.config, "n_embd", 0)))

    def _find_layers(self) -> list[torch.nn.Module]:
        if hasattr(self.model, "model") and hasattr(self.model.model, "layers"):
            return list(self.model.model.layers)
        if hasattr(self.model, "transformer") and hasattr(self.model.transformer, "h"):
            return list(self.model.transformer.h)
        raise ValueError(f"Unsupported HF model architecture for layer hooks: {type(self.model)}")

    def _final_norm(self, hidden: torch.Tensor) -> torch.Tensor:
        if hasattr(self.model, "model") and hasattr(self.model.model, "norm"):
            return self.model.model.norm(hidden)
        if hasattr(self.model, "transformer") and hasattr(self.model.transformer, "ln_f"):
            return self.model.transformer.ln_f(hidden)
        return hidden

    def _format_prompt(
        self,
        messages: list[dict[str, str]],
        reasoning_mode: Literal["direct", "cot"],
        assistant_prefill: str | None = None,
    ) -> str:
        if getattr(self.tokenizer, "chat_template", None):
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
            parts = [f"{m['role'].upper()}: {m['content']}" for m in messages]
            text = "\n".join(parts) + "\nASSISTANT:"
        if assistant_prefill:
            text += assistant_prefill
        return text

    @torch.no_grad()
    def _forward_capture(
        self,
        input_ids: torch.Tensor,
        capture_layers: list[int],
    ) -> tuple[torch.Tensor, dict[int, np.ndarray]]:
        captured: dict[int, np.ndarray] = {}
        handles = []

        def _make_hook(idx: int):
            def _hook(_mod, _inp, out):
                h = out[0] if isinstance(out, tuple) else out
                captured[idx] = h[0, -1, :].detach().float().cpu().numpy()

            return _hook

        for l_idx in capture_layers:
            handles.append(self._layers[l_idx].register_forward_hook(_make_hook(l_idx)))
        try:
            logits = self.model(input_ids=input_ids).logits
        finally:
            for handle in handles:
                handle.remove()
        return logits, captured

    @torch.no_grad()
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
        torch.manual_seed(seed)
        layers = self.sampled_layers() if capture_layers is None else capture_layers
        prompt_text = self._format_prompt(messages, reasoning_mode, assistant_prefill=assistant_prefill)
        enc = self.tokenizer(prompt_text, return_tensors="pt").to(self.device)
        input_ids = enc["input_ids"]
        prompt_len = input_ids.shape[1]

        last_prompt_hidden: dict[int, np.ndarray] = {}
        if layers:
            _, last_prompt_hidden = self._forward_capture(input_ids, layers)

        gen_kwargs = {
            "max_new_tokens": max_new_tokens,
            "do_sample": temperature > 0.0,
            "return_dict_in_generate": True,
            "output_scores": True,
            "pad_token_id": self.tokenizer.pad_token_id,
        }
        if temperature > 0.0:
            gen_kwargs["temperature"] = temperature

        gen = self.model.generate(input_ids=input_ids, **gen_kwargs)
        full_ids = gen.sequences
        new_ids = full_ids[0, prompt_len:]

        tokens: list[str] = []
        probs: list[float] = []
        logprobs: list[float] = []
        for step_idx, step_logits in enumerate(gen.scores):
            tok_id = int(new_ids[step_idx].item())
            lp = torch.log_softmax(step_logits[0].float(), dim=-1)[tok_id].item()
            tokens.append(self.tokenizer.decode([tok_id]))
            logprobs.append(float(lp))
            probs.append(float(np.exp(lp)))

        text = self.tokenizer.decode(new_ids, skip_special_tokens=True).strip()
        if assistant_prefill:
            text = f"{assistant_prefill}{text}".strip()

        last_answer_hidden: dict[int, np.ndarray] = {}
        if layers:
            _, last_answer_hidden = self._forward_capture(full_ids, layers)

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

    @torch.no_grad()
    def binary_choice_prob(
        self,
        messages: list[dict[str, str]],
        positive_word: str,
        negative_word: str,
        reasoning_mode: Literal["direct", "cot"] = "direct",
    ) -> float:
        prompt_text = self._format_prompt(messages, reasoning_mode="direct")
        input_ids = self.tokenizer(prompt_text, return_tensors="pt").input_ids.to(self.device)
        logits = self.model(input_ids=input_ids).logits[0, -1, :].float()
        pos_ids = self._candidate_token_ids(positive_word)
        neg_ids = self._candidate_token_ids(negative_word)
        probs_all = torch.softmax(logits, dim=-1)
        p_pos = float(probs_all[pos_ids].sum().item())
        p_neg = float(probs_all[neg_ids].sum().item())
        if p_pos + p_neg < 1e-9:
            pos_max = float(logits[pos_ids].max().item())
            neg_max = float(logits[neg_ids].max().item())
            pair = torch.tensor([pos_max, neg_max], dtype=torch.float32)
            return float(torch.softmax(pair, dim=0)[0].item())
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

    @torch.no_grad()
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
        clean_prompt = self._format_prompt(clean_messages, reasoning_mode="direct")
        pert_prompt = self._format_prompt(perturbed_messages, reasoning_mode="direct")
        clean_ids = self.tokenizer(clean_prompt, return_tensors="pt").input_ids.to(self.device)
        pert_ids = self.tokenizer(pert_prompt, return_tensors="pt").input_ids.to(self.device)

        clean_logits, clean_hidden = self._forward_capture(clean_ids, layers)
        pert_logits, pert_hidden = self._forward_capture(pert_ids, layers)

        pos_id = self._first_token_id(clean_target_text)
        neg_id = self._first_token_id(perturbed_target_text)
        if pos_id == neg_id:
            pos_id = int(torch.argmax(clean_logits[0, -1, :]).item())
            neg_id = int(torch.argmax(pert_logits[0, -1, :]).item())
            if pos_id == neg_id:
                top2 = torch.topk(clean_logits[0, -1, :], k=2).indices.tolist()
                neg_id = int(top2[1])

        def _logit_diff(logits_tensor: torch.Tensor) -> float:
            last = logits_tensor[0, -1, :].float()
            return float((last[pos_id] - last[neg_id]).item())

        clean_ld = _logit_diff(clean_logits)
        pert_ld = _logit_diff(pert_logits)
        denom = clean_ld - pert_ld
        use_kl_fallback = abs(denom) < 0.25

        clean_probs_dist = torch.softmax(clean_logits[0, -1, :].float(), dim=-1)
        pert_probs_dist = torch.softmax(pert_logits[0, -1, :].float(), dim=-1)
        base_tv = float(0.5 * torch.sum(torch.abs(clean_probs_dist - pert_probs_dist)).item()) + 1e-6

        def _measure_with_patch(layer_idx: int, patch_vec: np.ndarray) -> float:
            patch_t = torch.from_numpy(patch_vec).to(device=self.device, dtype=self.model.dtype)

            def _patch_hook(_mod, _inp, out):
                if isinstance(out, tuple):
                    h = out[0].clone()
                    h[0, -1, :] = patch_t
                    return (h,) + out[1:]
                h = out.clone()
                h[0, -1, :] = patch_t
                return h

            handle = self._layers[layer_idx].register_forward_hook(_patch_hook)
            try:
                patched_logits = self.model(input_ids=pert_ids).logits
            finally:
                handle.remove()

            if not use_kl_fallback:
                patched_ld = _logit_diff(patched_logits)
                return float(np.clip((patched_ld - pert_ld) / denom, -1.0, 1.5))
            patched_probs = torch.softmax(patched_logits[0, -1, :].float(), dim=-1)
            new_tv = float(0.5 * torch.sum(torch.abs(clean_probs_dist - patched_probs)).item())
            return float(np.clip((base_tv - new_tv) / base_tv, -1.0, 1.5))

        results: list[LayerPatchPoint] = []
        for l_idx in layers:
            rec = _measure_with_patch(l_idx, clean_hidden[l_idx])
            delta = clean_hidden[l_idx] - pert_hidden[l_idx]
            delta_norm = float(np.linalg.norm(delta))
            null_scores: list[float] = []
            for _ in range(max(n_null_controls, 2)):
                rand_dir = rng.normal(size=delta.shape).astype(np.float32)
                rand_dir /= np.linalg.norm(rand_dir) + 1e-8
                null_vec = pert_hidden[l_idx] + rand_dir * delta_norm
                null_scores.append(_measure_with_patch(l_idx, null_vec))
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

    @torch.no_grad()
    def logit_lens_top_tokens(
        self,
        hidden_vector: np.ndarray,
        top_k: int = 5,
    ) -> list[tuple[str, float]]:
        h = torch.from_numpy(hidden_vector).to(device=self.device, dtype=self.model.dtype).unsqueeze(0)
        h_norm = self._final_norm(h)
        logits = self.model.get_output_embeddings()(h_norm)[0].float()
        probs = torch.softmax(logits, dim=-1)
        top = torch.topk(probs, k=top_k)
        return [
            (self.tokenizer.decode([int(idx)]), round(float(val), 4))
            for idx, val in zip(top.indices.tolist(), top.values.tolist())
        ]
