"""Project a frozen run lock onto the inference-only deployment profile."""

import hashlib
import json
from pathlib import Path


def from_lock(lock):
    generation = lock["generation"]
    retrieval = generation["retrieval"]["config"]
    profile = {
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
    # Optional metadata. Older research locks omit these keys, so the Qwen
    # baseline profile stays byte-for-byte identical after projection.
    for key in ("chat_template", "decoding"):
        if key in generation:
            profile[key] = generation[key]
    for key in ("run_mode", "reproducible", "provider", "evaluation"):
        if key in lock:
            profile[key] = lock[key]
    return profile


def read_profile(path=None):
    source = Path(path) if path else Path(__file__).with_name("profile.json")
    profile = json.loads(source.read_text(encoding="utf-8"))
    if hashlib.sha256(profile["prompt"].encode()).hexdigest() != profile["prompt_sha256"]:
        raise ValueError("Frozen prompt checksum mismatch")
    return profile


def read_demo_profile():
    """Derive the serving prompt without changing the frozen research run."""
    profile = read_profile()
    profile["prompt"] += (
        "\nVới câu hỏi nhiều vế, xác định từng thông tin người dùng cần và trả lời "
        "từng vế có căn cứ bằng một nhận định riêng. Nếu điều kiện chung ở phần "
        "mở đầu Khoản còn mức hưởng nằm ở một Điểm, trình bày điều kiện chung "
        "với nguồn của Khoản và mức hưởng với nguồn của Điểm. Trong mỗi text "
        "chỉ dùng các chi tiết được chính quote của nhận định đó xác nhận. "
        "Khi một Điểm ghi trực tiếp mức hoặc thời hạn, có thể dùng nguyên văn "
        "Điểm đó làm text. Trước khi trả về JSON, rà lại các vế đã có căn cứ."
    )
    profile["prompt_sha256"] = hashlib.sha256(profile["prompt"].encode()).hexdigest()
    profile["run_id"] += "-demo-" + profile["prompt_sha256"][:8]
    return profile
