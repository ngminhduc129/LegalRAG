"""Publish a substitute-generator dev run into reports/audits as a static bundle."""

import argparse
import json
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "figures").mkdir(exist_ok=True)
    for name in ("metrics.json", "config.json", "sample.json"):
        shutil.copy2(args.run / name, args.output / name)
    shutil.copy2(args.run / "report.md", args.output / "README.md")
    records = [json.loads(line) for line in
               (args.run / "per_query.jsonl").read_text(encoding="utf-8").splitlines() if line]
    (args.output / "per_query.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for figure in sorted((args.run / "figures").glob("*.png")):
        shutil.copy2(figure, args.output / "figures" / figure.name)
    print(args.output, flush=True)


if __name__ == "__main__":
    main()
