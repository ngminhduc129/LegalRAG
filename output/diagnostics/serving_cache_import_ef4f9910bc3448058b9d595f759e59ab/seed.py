from pathlib import Path
import json
import subprocess
import tarfile
from legal_rag.serving.profile import read_profile
from legal_rag.serving.runtime import model_snapshot

p = read_profile()
files = json.loads(Path("src/legal_rag/serving/model_files.json").read_text(encoding="utf-8"))
pairs = [(p["encoder"], p["encoder_revision"]), (p["verifier"], p["nli_revision"])]
roots = [(model_snapshot(model, rev, False), model, rev) for model, rev in pairs]
# Only seed the two checksum-verified inference snapshots in the Compose volume.
command = ["docker", "compose", "run", "-T", "--rm", "--no-deps", "prepare", "tar", "-xf", "-", "-C", "/cache", "--skip-old-files"]
with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
    with tarfile.open(fileobj=proc.stdin, mode="w|", dereference=True) as archive:
        for root, model, rev in roots:
            prefix = "hub/models--" + model.replace("/", "--") + "/snapshots/" + rev
            for name in files[rev]:
                archive.add(root / name, arcname=prefix + "/" + name, recursive=False)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit(proc.returncode)
