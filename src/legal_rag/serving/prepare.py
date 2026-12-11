"""Materialize the frozen serving index and warm the model cache for Compose."""

import hashlib
import os
import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, is_zipfile

from .runtime import load_runtime, read_profile, verified_file


def prepare_index(source, destination, expected):
    archived = is_zipfile(source)
    if archived and destination.is_file():
        with destination.open("rb") as cached:
            if hashlib.file_digest(cached, "sha256").hexdigest() == expected:
                return

    with NamedTemporaryFile(dir=destination.parent, delete=False) as temp:
        staged = Path(temp.name)
    try:
        with staged.open("w+b") as output:
            if archived:
                with ZipFile(source) as archive, archive.open("bge_m3.pkl") as member:
                    shutil.copyfileobj(member, output)
            else:
                with source.open("rb") as original:
                    shutil.copyfileobj(original, output)
            output.seek(0)
            verified_file(output, expected)
        staged.replace(destination)
    finally:
        staged.unlink(missing_ok=True)


if __name__ == "__main__":
    profile = read_profile()
    destination = Path("/index/bge.pkl")
    prepare_index(Path("/input/index"), destination, profile["index_sha256"])
    os.environ["INDEX_PATH"] = str(destination)
    load_runtime(profile, {}, download=True)
