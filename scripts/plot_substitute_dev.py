"""Render descriptive charts for the substitute-generator dev comparison."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SNIPPET = 34
BLUE = "#0072B2"
ORANGE = "#D55E00"
STATUS_COLORS = {
    "automated_support": "#009E73",
    "quote_unverified": "#E69F00",
    "wrong_document": "#D55E00",
    "needs_review": "#999999",
    "automated_contradiction": "#CC79A7",
    "source_outside_context": "#56B4E9",
    "invalid_claim": "#F0E442",
}


def shorten(query_id):
    text = query_id.removeprefix("gold_")
    return text if len(text) <= SNIPPET else text[:SNIPPET - 1] + "…"


def labels(ax, title, xlabel):
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    if xlabel:
        ax.set_xlabel(xlabel)
    ax.grid(axis="x", color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)


def outcome_chart(metrics, destination):
    names = ["answered", "abstained", "invalid_json"]
    qwen = [metrics["outcomes"]["qwen"].get(name, 0) for name in names]
    nemotron = [metrics["outcomes"]["nemotron"].get(name, 0) for name in names]
    figure, ax = plt.subplots(figsize=(6.4, 3.6))
    positions = range(len(names))
    width = 0.36
    ax.bar([p - width / 2 for p in positions], qwen, width, label="Qwen2.5-7B (frozen)",
           color=BLUE)
    ax.bar([p + width / 2 for p in positions], nemotron, width, label="Nemotron Ultra (free)",
           color=ORANGE)
    for index, value in enumerate(qwen):
        ax.text(index - width / 2, value + 0.1, str(value), ha="center", fontsize=8)
    for index, value in enumerate(nemotron):
        ax.text(index + width / 2, value + 0.1, str(value), ha="center", fontsize=8)
    ax.set_xticks(list(positions), [name.replace("_", " ") for name in names])
    ax.set_ylabel("Số câu")
    labels(ax, f"Outcome trên {metrics['sample_count']} câu dev", None)
    ax.legend(frameon=False, fontsize=8)
    figure.tight_layout()
    figure.savefig(destination / "outcomes.png", dpi=160)
    plt.close(figure)


def status_chart(metrics, destination):
    names = [name for name in STATUS_COLORS
             if metrics["claims"]["qwen"]["status_counts"].get(name)
             or metrics["claims"]["nemotron"]["status_counts"].get(name)]
    figure, ax = plt.subplots(figsize=(6.8, 3.8))
    left_qwen = 0
    left_nemotron = 0
    for name in names:
        qwen = metrics["claims"]["qwen"]["status_counts"].get(name, 0)
        nemotron = metrics["claims"]["nemotron"]["status_counts"].get(name, 0)
        ax.barh(1, qwen, left=left_qwen, color=STATUS_COLORS[name], height=0.55,
                label=name.replace("_", " "))
        ax.barh(0, nemotron, left=left_nemotron, color=STATUS_COLORS[name], height=0.55)
        left_qwen += qwen
        left_nemotron += nemotron
    ax.set_yticks([0, 1], ["Nemotron", "Qwen"])
    ax.set_xlabel("Số claim")
    labels(ax, "Trạng thái claim theo grounding", "Số claim")
    ax.grid(axis="x", color="#dddddd", linewidth=0.6)
    ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.28))
    figure.tight_layout()
    figure.savefig(destination / "claim_status.png", dpi=160, bbox_inches="tight")
    plt.close(figure)


def paired_rate_chart(metrics, destination):
    rows = metrics["per_query"]
    figure, ax = plt.subplots(figsize=(6.8, max(3.4, 0.32 * len(rows) + 1.4)))
    for index, row in enumerate(rows):
        ax.plot([row["supported_rate_qwen"], row["supported_rate_nemotron"]], [index, index],
                color="#bbbbbb", linewidth=1.4, zorder=1)
        ax.scatter(row["supported_rate_qwen"], index, color=BLUE, s=28, zorder=2)
        ax.scatter(row["supported_rate_nemotron"], index, color=ORANGE, s=28, zorder=2)
    qwen_mean = metrics["claims"]["supported_rate_qwen"]
    nemotron_mean = metrics["claims"]["supported_rate_nemotron"]
    ax.axvline(qwen_mean, color=BLUE, linestyle="--", linewidth=1, alpha=0.7)
    ax.axvline(nemotron_mean, color=ORANGE, linestyle="--", linewidth=1, alpha=0.7)
    ax.set_yticks(range(len(rows)), [shorten(row["query_id"]) for row in rows], fontsize=8)
    ax.set_xlim(-0.05, 1.05)
    ax.set_xlabel("Tỉ lệ claim được chấp nhận (automated_support / tổng claim)")
    labels(ax, "Tỉ lệ claim được chấp nhận theo từng câu", "")
    ax.scatter([], [], color=BLUE, label=f"Qwen (trung bình {qwen_mean:.0%})")
    ax.scatter([], [], color=ORANGE, label=f"Nemotron (trung bình {nemotron_mean:.0%})")
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2)
    figure.tight_layout()
    figure.savefig(destination / "supported_rate_paired.png", dpi=160)
    plt.close(figure)


def citation_chart(metrics, destination):
    rows = metrics["per_query"]
    figure, ax = plt.subplots(figsize=(6.8, max(3.2, 0.3 * len(rows) + 1.2)))
    positions = range(len(rows))
    for index, row in enumerate(rows):
        value = row["citation_f1"]
        color = BLUE if value is not None else "#cccccc"
        ax.barh(index, value or 0.0, color=color, height=0.6)
        text = "n/a" if value is None else f"{value:.2f}"
        ax.text((value or 0.0) + 0.02, index, text, va="center", fontsize=7)
    ax.set_yticks(list(positions), [shorten(row["query_id"]) for row in rows], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.1)
    ax.set_xlabel("F1 tập chunk_id được trích so với Qwen (n/a: cả hai phía không có trích dẫn)")
    labels(ax, "Mức trùng trích dẫn với Qwen", None)
    figure.tight_layout()
    figure.savefig(destination / "citation_f1.png", dpi=160)
    plt.close(figure)


def latency_chart(metrics, destination):
    rows = metrics["per_query"]
    figure, ax = plt.subplots(figsize=(6.4, 3.4))
    positions = range(len(rows))
    values = [row["latency_ms"] for row in rows]
    ax.bar(list(positions), values, color=ORANGE, width=0.65)
    ax.axhline(metrics["latency_ms"]["p50"], color="#333333", linestyle="--", linewidth=1,
               label=f"p50 = {metrics['latency_ms']['p50']:.0f} ms")
    ax.axhline(metrics["latency_ms"]["p95"], color="#999999", linestyle=":", linewidth=1,
               label=f"p95 = {metrics['latency_ms']['p95']:.0f} ms")
    ax.set_xticks(list(positions), [str(index + 1) for index in positions])
    ax.set_xlabel("Câu trong mẫu")
    ax.set_ylabel("ms")
    labels(ax, "Độ trễ Nemotron cho từng request", "Câu")
    ax.legend(frameon=False, fontsize=8)
    figure.tight_layout()
    figure.savefig(destination / "latency.png", dpi=160)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    metrics = json.loads((args.run / "metrics.json").read_text(encoding="utf-8"))
    args.output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    outcome_chart(metrics, args.output)
    status_chart(metrics, args.output)
    paired_rate_chart(metrics, args.output)
    citation_chart(metrics, args.output)
    latency_chart(metrics, args.output)
    print(args.output, flush=True)


if __name__ == "__main__":
    main()
