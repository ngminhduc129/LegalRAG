"""Read-only CPU inference over hash-verified DOCX artifacts."""

import hashlib
import json
import os
import pickle
from pathlib import Path

import numpy as np

from .profile import read_profile


def verified_file(handle, expected):
    if hashlib.file_digest(handle, "sha256").hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch: {handle.name}")
    handle.seek(0)


def load_artifacts(profile, corpus, index, status):
    with Path(corpus).open("rb") as stream:
        expected = profile["corpus_sha256"]
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            # Git can check out the frozen CRLF corpus with LF record separators.
            stream.seek(0)
            digest = hashlib.sha256()
            for line in stream:
                if line.endswith(b"\n") and not line.endswith(b"\r\n"):
                    line = line[:-1] + b"\r\n"
                digest.update(line)
            if digest.hexdigest() != expected:
                raise ValueError(f"SHA-256 mismatch: {stream.name}")
        stream.seek(0)
        chunks = [json.loads(line.decode("utf-8")) for line in stream if line.strip()]
    chunks = [chunk for chunk in chunks if chunk.get("retrieval_eligible", True)]
    ids = [chunk["chunk_id"] for chunk in chunks]
    if len(set(ids)) != len(ids) or len(ids) < profile["top_k"]:
        raise ValueError("Invalid eligible corpus IDs")
    status["corpus"] = "ready"
    with Path(index).open("rb") as stream:
        verified_file(stream, profile["index_sha256"])
        data = pickle.load(stream)
    if list(data["doc_ids"]) != ids:
        raise ValueError("Index IDs differ from the ordered corpus")
    vectors = data["embeddings"]
    if (vectors.ndim != 2 or len(vectors) != len(ids) or not np.isfinite(vectors).all()
            or not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-5)):
        raise ValueError("Invalid normalized embedding matrix")
    status["index"] = "ready"
    return chunks, vectors


def model_snapshot(model, revision, download):
    from huggingface_hub import snapshot_download

    files = json.loads(Path(__file__).with_name("model_files.json").read_text(encoding="utf-8"))[revision]
    root = Path(snapshot_download(model, revision=revision, allow_patterns=list(files),
                                  local_files_only=not download))
    if root.name != revision:
        raise ValueError(f"Unexpected snapshot revision for {model}")
    for name, expected in files.items():
        path = root / name
        with path.open("rb") as stream:
            if len(expected) == 64:
                verified_file(stream, expected)
            else:
                # HF records ordinary Git blobs by SHA-1 of header + contents.
                header = f"blob {path.stat().st_size}\0".encode()
                if hashlib.sha1(header + stream.read()).hexdigest() != expected:
                    raise ValueError(f"Git blob mismatch: {name}")
    # A second weight/config file can change which implementation is loaded.
    extras = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    extras -= set(files) | {"README.md", ".gitattributes"}
    if extras:
        raise ValueError(f"Unexpected files in {model} snapshot: {sorted(extras)}")
    return root


class Runtime:
    def __init__(self, profile, chunks, vectors, encoder, tokenizer, verifier):
        self.profile = profile
        self.chunks = chunks
        self.vectors = vectors
        self.encoder = encoder
        self.tokenizer = tokenizer
        self.verifier = verifier
        self.labels = {int(k): v.lower() for k, v in verifier.config.id2label.items()}
        if set(self.labels.values()) != {"entailment", "neutral", "contradiction"}:
            raise ValueError("Unexpected verifier labels")

    def search(self, question):
        query = self.encoder.encode([question], normalize_embeddings=True)
        scores = (query @ self.vectors.T)[0]
        indices = np.argsort(-scores, kind="stable")[:self.profile["top_k"]]
        return [(self.chunks[i], float(scores[i])) for i in indices]

    def classify(self, claims):
        import torch

        tokens = self.tokenizer([c["quote"] for c in claims], [c["text"] for c in claims],
                                padding=True, truncation="only_first",
                                max_length=self.profile["nli_max_length"], return_tensors="pt")
        with torch.inference_mode():
            scores = self.verifier(**tokens).logits.float().softmax(-1).tolist()
        return [{self.labels[i]: value for i, value in enumerate(row)} for row in scores]


def load_runtime(profile, status, download=False):
    from sentence_transformers import SentenceTransformer
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    chunks, vectors = load_artifacts(profile, os.getenv("CORPUS_PATH", "/artifacts/corpus.jsonl"),
                                     os.getenv("INDEX_PATH", "/artifacts/bge.pkl"), status)
    path = model_snapshot(profile["encoder"], profile["encoder_revision"], download)
    encoder = SentenceTransformer(str(path), device="cpu", local_files_only=True)
    encoder.max_seq_length = profile["encoder_max_length"]
    status["encoder"] = "ready"
    path = model_snapshot(profile["verifier"], profile["nli_revision"], download)
    tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
    verifier = AutoModelForSequenceClassification.from_pretrained(path, local_files_only=True).cpu().eval()
    runtime = Runtime(profile, chunks, vectors, encoder, tokenizer, verifier)
    status["verifier"] = "ready"
    return runtime


if __name__ == "__main__":
    profile = read_profile()
    status = {}
    load_runtime(profile, status, download=True)
    print(json.dumps({"run_id": profile["run_id"], "components": status}))
