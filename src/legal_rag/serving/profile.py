"""Project a frozen research lock onto the inference-only deployment profile."""

import hashlib
import json
from pathlib import Path


def from_lock(lock):
    generation = lock["generation"]
    retrieval = generation["retrieval"]["config"]
    return {
        "run_id": lock["run"], "source_commit": lock["git"],
        "corpus_sha256": lock["files"]["corpus.jsonl"],
        "index_sha256": lock["files"]["bge.pkl"],
        "runner_sha256": lock["files"]["generate.py"],
        "prompt_sha256": lock["prompt_sha256"],
        "encoder": retrieval["model"], "encoder_revision": retrieval["revision"],
        # The frozen retrieve.py sets this on the BGE encoder.
        "encoder_max_length": 512,
        **{key: generation[key] for key in (
            "generator", "generator_revision", "verifier", "nli_revision", "prompt",
            "top_k", "context_policy", "max_new_tokens", "sampling", "seed",
            "semantic_threshold", "nli_max_length", "quantization",
        )},
    }


def read_profile():
    profile = json.loads(Path(__file__).with_name("profile.json").read_text(encoding="utf-8"))
    if hashlib.sha256(profile["prompt"].encode()).hexdigest() != profile["prompt_sha256"]:
        raise ValueError("Frozen prompt checksum mismatch")
    return profile
