"""Qwen instruction-tuned generator for Vietnamese Legal RAG."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence

from legal_rag.generation.prompt import build_messages, check_citation_grounding


@dataclass
class GenerationResult:
    answer: str
    citations: Dict[str, Any]
    model_name: str
    num_context_chunks: int


class QwenGenerator:
    """Wrapper around Qwen2.5-Instruct models (4-bit supported for Colab T4)."""

    def __init__(
        self,
        model_name: str = "Qwen/Qwen2.5-7B-Instruct",
        load_in_4bit: bool = True,
        temperature: float = 0.0,
        max_new_tokens: int = 1024,
        seed: int = 42,
        device_map: str = "auto",
    ):
        self.model_name = model_name
        self.load_in_4bit = load_in_4bit
        self.temperature = temperature
        self.max_new_tokens = max_new_tokens
        self.seed = seed
        self.device_map = device_map
        self._model = None
        self._tokenizer = None

    def _load(self) -> None:
        if self._model is not None and self._tokenizer is not None:
            return
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        torch.manual_seed(self.seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(self.seed)

        model_kwargs: Dict[str, Any] = {"device_map": self.device_map}
        if self.load_in_4bit and torch.cuda.is_available():
            from transformers import BitsAndBytesConfig

            model_kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
            )
        elif torch.cuda.is_available():
            model_kwargs["torch_dtype"] = torch.float16
        else:
            model_kwargs["torch_dtype"] = torch.float32

        self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self._model = AutoModelForCausalLM.from_pretrained(
            self.model_name, **model_kwargs
        )
        self._model.eval()

    def generate(
        self,
        question: str,
        chunks: Sequence[Dict[str, Any]],
        system_prompt: Optional[str] = None,
    ) -> GenerationResult:
        """Generate a grounded answer from retrieved legal chunks."""
        self._load()
        import torch

        messages = build_messages(question, chunks, system_prompt=system_prompt)
        prompt_text = self._tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self._tokenizer([prompt_text], return_tensors="pt").to(
            self._model.device
        )

        gen_kwargs: Dict[str, Any] = {
            "max_new_tokens": self.max_new_tokens,
            "do_sample": self.temperature > 0.0,
            "pad_token_id": self._tokenizer.eos_token_id,
        }
        if self.temperature > 0.0:
            gen_kwargs["temperature"] = self.temperature

        with torch.no_grad():
            output_ids = self._model.generate(**inputs, **gen_kwargs)

        prompt_len = inputs["input_ids"].shape[1]
        new_tokens = output_ids[0][prompt_len:]
        answer = self._tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
        citations = check_citation_grounding(answer, chunks)
        return GenerationResult(
            answer=answer,
            citations=citations,
            model_name=self.model_name,
            num_context_chunks=len(chunks),
        )
