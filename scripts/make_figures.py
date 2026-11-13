"""Render the README's supporting chart from results/eval.json. Same visual
system as forge-llm, forge-align, council and sentinel on purpose -- this is
the one static chart in the repo; the lead visual is the animated web UI
recorded by scripts/record_gif.py.

    python scripts/make_figures.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path("docs/assets")
RES = Path("results")

BG, PANEL = "#0d0c0b", "#131211"
INK, INK2, INK3 = "#ede7de", "#aaa299", "#7a736c"
GRID = "#24221f"
EMBER, TEMPER = "#d95926", "#3987e5"

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": PANEL, "savefig.facecolor": BG,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "axes.titlecolor": INK, "axes.titleweight": "semibold",
    "axes.titlesize": 12.5, "axes.titlelocation": "left", "axes.titlepad": 12, "axes.labelsize": 10,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8, "grid.linestyle": "-",
    "xtick.color": INK3, "ytick.color": INK3, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.minor.size": 0, "ytick.minor.size": 0,
    "xtick.major.pad": 6, "ytick.major.pad": 6, "axes.axisbelow": True,
    "font.family": ["Segoe UI", "DejaVu Sans"], "lines.linewidth": 2.2, "lines.solid_capstyle": "round",
    "legend.frameon": False, "legend.fontsize": 9.5, "legend.labelcolor": INK2,
    "figure.dpi": 110, "savefig.dpi": 200,
})


def recall_by_query(rows: list[dict], out: Path) -> None:
    labels = [f"q{i + 1}" for i in range(len(rows))]
    arabic = [r["arabic"]["recall@5"] for r in rows]
    naive = [r["naive"]["recall@5"] for r in rows]
    x = list(range(len(rows)))
    w = 0.36

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.bar([i - w / 2 for i in x], arabic, width=w, color=EMBER, label="Arabic-aware (normalise + light-stem)")
    ax.bar([i + w / 2 for i in x], naive, width=w, color=TEMPER, label="naive (tokenise only)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("recall@5")
    ax.set_title("Same BM25 math, same pages -- only the analyzer differs")
    ax.annotate("q6-q8 use the bare root as a control", xy=(7, 1.0), xytext=(-150, 14),
                textcoords="offset points", color=INK2, fontsize=9,
                arrowprops={"arrowstyle": "-", "color": INK3, "lw": 1})
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.14), ncol=2)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    eval_path = RES / "eval.json"
    if eval_path.exists():
        data = json.loads(eval_path.read_text(encoding="utf-8"))
        recall_by_query(data["per_query"], OUT / "recall_by_query.png")
    print("[make_figures] wrote figures to docs/assets/")
