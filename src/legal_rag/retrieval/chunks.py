"""Select retrieval inputs and validate persisted index provenance."""

import hashlib
import json
import os
import pickle
from pathlib import Path
from tempfile import NamedTemporaryFile


def load_chunks(path, retrieval_eligible_only=True):
    with Path(path).open(encoding="utf-8") as handle:
        chunks = (json.loads(line) for line in handle if line.strip())
        return [chunk for chunk in chunks
                if not retrieval_eligible_only or chunk.get("retrieval_eligible") is not False]


def fingerprint(chunks):
    digest = hashlib.sha256()
    for chunk in chunks:
        encoded = json.dumps(chunk, ensure_ascii=False, sort_keys=True).encode("utf-8")
        digest.update(encoded + b"\n")
    return digest.hexdigest()


def validate_index(data, chunks_path, settings):
    stored = data.get("chunks_sha256")
    if stored is None:
        stored = fingerprint(data["documents"])
    if stored != fingerprint(load_chunks(chunks_path)):
        raise ValueError(f"Index corpus differs from {chunks_path}. Rebuild or select another index.")
    for key, requested in settings.items():
        if data.get(key) != requested:
            raise ValueError(f"Index {key}={data.get(key)!r}, requested {requested!r}. Rebuild or select another index.")


def save_index(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with handle:
            pickle.dump(data, handle)
        os.replace(handle.name, path)
    finally:
        Path(handle.name).unlink(missing_ok=True)
