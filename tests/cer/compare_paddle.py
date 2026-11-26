"""Measure raw character error rate on the frozen OCR development pages."""

import argparse
import hashlib
import json
import subprocess
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

from compute_cer import GT_DIR, IMG_DIR, OCR_TESS_DIR, PAGES, levenshtein
from legal_rag.corpus import ocr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-dir", type=Path, default=Path("tests/cer/runs"))
    parser.add_argument("--tesseract-config", required=True, help="Reference cache config hash")
    args = parser.parse_args()
    run_id = uuid4().hex
    run_dir = args.runs_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    engine = ocr.PaddleEngine()
    config = {
        "run_id": run_id,
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in (Path(ocr.__file__), Path(__file__), Path(__file__).with_name("compute_cer.py"))},
        "versions": {pkg: version(pkg) for pkg in ("paddleocr", "paddlepaddle")},
        "device": "cpu" if not engine._engine().args.use_gpu else "gpu",
        "paddle": engine.cache_params(),
        "tesseract_config": args.tesseract_config,
        "metric": "Raw Levenshtein edits / reference characters, including whitespace",
    }
    (run_dir / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    rows = []
    for name, _, page in PAGES:
        ref_path = GT_DIR / f"{name}.txt"
        image = (IMG_DIR / f"{name}.png").read_bytes()
        ref = ref_path.read_text(encoding="utf-8")
        if not ref:
            raise ValueError(f"Empty reference: {ref_path}")
        doc = name.rsplit("_p", 1)[0]
        cache = OCR_TESS_DIR / doc / args.tesseract_config / f"page-{page:03d}.json"
        cached = json.loads(cache.read_text(encoding="utf-8"))
        tess = cached.get("text") or "\n".join(cached["lines"])
        paddle = "\n".join(engine.ocr_image(image))
        (run_dir / f"{name}.txt").write_text(paddle, encoding="utf-8")
        edits = {key: levenshtein(ref, hyp) for key, hyp in (("paddle", paddle), ("tesseract", tess))}
        row = {"page": name, "ref_chars": len(ref), "edits": edits,
               "image_sha256": hashlib.sha256(image).hexdigest(),
               "reference_sha256": hashlib.sha256(ref_path.read_bytes()).hexdigest(),
               "cache_sha256": hashlib.sha256(cache.read_bytes()).hexdigest(),
               "cer": {key: count / len(ref) for key, count in edits.items()}}
        rows.append(row)
        print(name, row["cer"], flush=True)
    metrics = {"run_id": run_id, "pages": rows, "micro_cer": {
        key: sum(row["edits"][key] for row in rows) / sum(row["ref_chars"] for row in rows)
        for key in ("paddle", "tesseract")}}
    (run_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(run_dir, metrics["micro_cer"])


if __name__ == "__main__":
    main()
