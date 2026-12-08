"""Render the end-to-end system flow diagram for the serving stack."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

INK = "#1a202c"
MUTED = "#5b6472"
ARROW = "#5b6472"

STYLES = {
    "artifact": ("#e8f1fa", "#8fb6d8"),
    "runtime": ("#f0f2f5", "#b3bcc8"),
    "query": ("#e6f4ec", "#8bc3a3"),
    "generate": ("#fdf3e2", "#dfb473"),
    "answer": ("#ffffff", "#7f8c9b"),
    "error": ("#fbeaea", "#d69a9a"),
}


def box(ax, x, y, w, h, text, kind="answer", size=9.5, weight="normal"):
    face, edge = STYLES[kind]
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.7",
                           linewidth=1.15, facecolor=face, edgecolor=edge, zorder=3)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            color=INK, fontweight=weight, linespacing=1.35, zorder=4)


def arrow(ax, start, end, style="-|>", linestyle="-", color=ARROW, rad=0.0, width=1.25):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style, mutation_scale=13,
                                 linewidth=width, color=color, linestyle=linestyle,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2,
                                 zorder=2))


def lane(ax, x, y, w, h, label):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#fbfcfe", edgecolor="#e4e8ee",
                           linewidth=0.9, linestyle=(0, (4, 3)), zorder=0))
    ax.text(x + 0.6, y + h - 0.9, label, ha="left", va="top", fontsize=9.5,
            color="#46505f", fontweight="bold", zorder=1)


def text(ax, x, y, value, size=8.2, color=MUTED, ha="left", style="normal"):
    ax.text(x, y, value, fontsize=size, color=color, ha=ha, va="center",
            style=style, zorder=4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("docs"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5})
    figure, ax = plt.subplots(figsize=(16, 10))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # A. Offline artifacts
    lane(ax, 1.5, 78, 97, 20, "A. XÂY DỰNG ARTIFACT (OFFLINE)")
    y, h = 82.5, 9.5
    box(ax, 4, y, 10, h, "Văn bản DOCX\n(pháp luật lao động)", "artifact")
    box(ax, 17, y, 17, h, "Parse + chunk\nĐiều / Khoản / Điểm", "artifact")
    box(ax, 37, y, 12, h, "corpus.jsonl\n(chunk pháp lý)", "artifact")
    box(ax, 52, y, 13, h, "BGE-M3\nembeddings", "artifact")
    box(ax, 68, y, 20, h, "bge.pkl + lock.json\nSHA-256 corpus/index", "artifact")
    for start, end in [((14, 87), (17, 87)), ((34, 87), (37, 87)),
                       ((49, 87), (52, 87)), ((65, 87), (68, 87))]:
        arrow(ax, start, end)

    # B. Runtime startup
    lane(ax, 1.5, 61, 97, 15, "B. KHỞI ĐỘNG API & SỨC KHỎE")
    box(ax, 4, 63.5, 38, 8.5, "Nạp artifact: kiểm tra SHA-256\nnạp BGE-M3 + NLI vào bộ nhớ", "runtime", 9.0)
    box(ax, 48, 63.5, 20, 8.5, "/health/ready\ncomponents + qwen", "runtime", 9.0)
    box(ax, 74, 63.5, 22, 8.5, "substitute / revision\n→ cảnh báo trên UI", "runtime", 9.0)
    arrow(ax, (42, 67.7), (48, 67.7))
    arrow(ax, (68, 67.7), (74, 67.7))
    arrow(ax, (76, 82.4), (35, 72.1), linestyle="--", color="#8a94a3")
    text(ax, 55, 79.2, "đối chiếu checksum", 7.8, "#6b7686", "center")

    # C. Query and retrieval
    lane(ax, 1.5, 37, 97, 21, "C. TRUY VẤN")
    y, h = 41.5, 10
    box(ax, 3, y, 8, h, "Người\ndùng", "query")
    box(ax, 14, y, 10, h, "UI\n/ui", "query")
    box(ax, 27, y, 15, h, "FastAPI\n/v1/answer\n/v1/retrieve", "query", 8.8)
    box(ax, 45, y, 13, h, "BGE-M3\nencode câu hỏi", "query", 9.0)
    box(ax, 61, y, 14, h, "Cosine top-5\ntrên bge.pkl", "query", 9.0)
    box(ax, 78, y, 18, h, "Dựng context S1–S5\nnội dung + metadata\n+ hiệu lực", "query", 8.8)
    for start, end in [((11, 46.5), (14, 46.5)), ((24, 46.5), (27, 46.5)),
                       ((42, 46.5), (45, 46.5)), ((58, 46.5), (61, 46.5)),
                       ((75, 46.5), (78, 46.5))]:
        arrow(ax, start, end)

    # D. Generation and grounding
    lane(ax, 1.5, 7, 97, 28, "D. SINH CÂU TRẢ LỜI & KIỂM CHỨNG")
    y, h = 20, 10.5
    box(ax, 78, y, 18, h, "Generator\nQwen2.5-7B-Instruct\n(hoặc model thay thế)", "generate", 8.7)
    box(ax, 51, y, 22, h, "Grounding\nsource S1–S5 · document_id\nquote nguyên văn", "generate", 8.7)
    box(ax, 29, y, 17, h, "NLI mDeBERTa\nentailment ≥ 0.8", "generate", 8.9)
    box(ax, 3, y, 21, h, "Câu trả lời\nclaim automated_support\n+ trích dẫn + hiệu lực", "answer", 8.7)
    arrow(ax, (87, 41.3), (87, 30.8))
    arrow(ax, (78, 25.2), (73, 25.2))
    arrow(ax, (51, 25.2), (46, 25.2))
    arrow(ax, (29, 25.2), (24, 25.2))

    # Terminal and branches
    box(ax, 3, 8.5, 21, 7.5, "UI /ui hiển thị\ncitations · nguồn · cảnh báo", "answer", 8.6)
    arrow(ax, (13.5, 19.8), (13.5, 16.2))
    box(ax, 76, 8.5, 20, 7.5, "invalid_json\n(không parse được JSON)", "error", 8.2)
    arrow(ax, (92, 19.8), (92, 16.2), color="#b06a6a")
    text(ax, 91, 18.0, "JSON lỗi", 7.6, "#9b5c5c", "right")
    box(ax, 50, 8.5, 20, 7.5, "insufficient_evidence\n(không claim nào đạt)", "error", 8.2)
    arrow(ax, (40, 19.8), (58, 16.2), color="#b06a6a")
    text(ax, 48.5, 18.0, "không claim đạt", 7.6, "#9b5c5c", "right")

    text(ax, 3, 3.2,
         "Ghi chú: top-5, prompt, ngưỡng NLI 0.8 và corpus/index là cấu hình đóng băng của run docx_full_9f23cb. "
         "Model sinh có thể thay bằng endpoint tương thích OpenAI nhưng không tương đương run gốc.",
         8.0, "#6b7686")

    figure.savefig(args.output / "system_flow.png", dpi=200, bbox_inches="tight",
                   facecolor="white")
    figure.savefig(args.output / "system_flow.svg", bbox_inches="tight", facecolor="white")
    plt.close(figure)
    print(args.output / "system_flow.png", flush=True)


if __name__ == "__main__":
    main()
