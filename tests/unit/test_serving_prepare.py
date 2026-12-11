import hashlib
from zipfile import ZipFile

import pytest

from legal_rag.serving.prepare import prepare_index


def test_restore_and_reuse_serving_index(tmp_path):
    payload = b"frozen index"
    digest = hashlib.sha256(payload).hexdigest()
    archive = tmp_path / "indexes.zip"
    with ZipFile(archive, "w") as bundle:
        bundle.writestr("bge_m3.pkl", payload)
    destination = tmp_path / "bge.pkl"
    prepare_index(archive, destination, digest)
    assert destination.read_bytes() == payload
    modified = destination.stat().st_mtime_ns
    prepare_index(archive, destination, digest)
    assert destination.stat().st_mtime_ns == modified

    override = tmp_path / "override.pkl"
    override.write_bytes(b"wrong index")
    with pytest.raises(ValueError, match="SHA-256"):
        prepare_index(override, destination, digest)
    assert destination.read_bytes() == payload
