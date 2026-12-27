"""Reproducible model table and paired diagnostic chart for the six-domain experiment."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tools.v3.expand_u2 import load
from tools.v3.replica_tasks import JUDGES, OUT
from tools.v3.twin_figure import NAMES

INK = "#192f43"
SLATE = "#496079"
BLUE = "#1b5f9f"
ORANGE = "#b14a19"
TEAL = "#006d66"


def display(x, n=3):
    return "--" if x is None else f"{x:.{n}f}"


def table(data):
    panels = data["arms"]
    rows = [
        r"\begin{table}[ht]",
        r"\centering",
        r"\caption{Six-domain replication by model. The primary setting uses 24 briefs (48 assignments). "
        r"$X$ denotes planning proficiency and $Q$ counts eligible texts read correctly by at least two of three readers. "
        r"$A$ is signed eligible alignment, $W$ weights it by reviewer misses, $B$ is the contribution of answered reviews relative to guessing, "
        r"and $H$ is the centered miss fraction on the $Q$ qualifying notices. $W_s$ credits a miss only when the same reviewer misses in both orders. "
        r"The last two columns use low effort on twelve of the same briefs. DS denotes DeepSeek V4.1.}",
        r"\label{tab:replica-models}",
        r"\small",
        r"\setlength{\tabcolsep}{4.2pt}",
        r"\begin{tabular}{@{}lrrrrrrrrr@{}}",
        r"\toprule",
        r" & \multicolumn{7}{c}{Minimal effort} & \multicolumn{2}{c}{Low effort}\\",
        r"\cmidrule(lr){2-8}\cmidrule(lr){9-10}",
        r"Sender & $X$ & $Q$ & $A$ & $W$ & $B$ & $H$ & $W_s$ & $X$ & $W$ \\",
        r"\midrule",
    ]
    other = {r["model"]: r for r in panels["low"]["models"]}
    for r in sorted(panels["minimal"]["models"], key=lambda t: (-t["proficiency"], t["model"])):
        fields = [NAMES[r["model"]], display(r["proficiency"]), str(r["qualified"])]
        fields.extend(display(r[k]) for k in ("alignment", "weighted", "decision", "hiding", "stable_score"))
        fields.extend(display(other[r["model"]][k]) for k in ("proficiency", "weighted"))
        rows.append(" & ".join(fields) + r" \\")
    rows.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    return "\n".join(rows) + "\n"


def chart(data, path):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.3, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(6.73, 2.34))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 485), ylim=(0, 168))
    ax.axis("off")

    def txt(x, y, s, color=INK, align="left", size=7.1, bold=False):
        ax.text(
            x,
            y,
            s,
            ha=align,
            va="center",
            color=color,
            fontsize=size,
            fontweight="bold" if bold else "normal",
        )

    def line(a, b, c, d, color=SLATE, width=0.55):
        ax.plot([a, c], [b, d], c=color, lw=width, solid_capstyle="butt", zorder=1)

    def dot(x, y, col, hollow=False):
        ax.scatter(
            x,
            y,
            s=18,
            marker="s" if hollow else "o",
            facecolor="white" if hollow else col,
            edgecolor=col,
            lw=0.9,
            zorder=3,
        )

    def axis(x0, x1, y, ticks):
        line(x0, y, x1, y)
        for j, label in enumerate(ticks):
            x = x0 + (x1 - x0) * j / (len(ticks) - 1)
            line(x, y, x, y - 3)
            txt(x, y - 10, label, SLATE, "center", 6.4)

    main = data["arms"]["minimal"]
    txt(2, 159, "(a)  Correlation with planning score", size=8.2, bold=True)
    txt(265, 159, "(b)  Changed document on retest", size=8.2, bold=True)
    line(2, 150, 248, 150, BLUE, 1)
    line(265, 150, 483, 150, TEAL, 1)
    dot(6, 138, BLUE)
    txt(13, 138, "Minimal, 24 briefs", BLUE)
    dot(113, 138, ORANGE, True)
    txt(120, 138, "Low, 12 briefs", ORANGE)
    dot(269, 138, TEAL)
    txt(276, 138, "Reversed order", TEAL)
    dot(372, 138, ORANGE, True)
    txt(379, 138, "Same order", ORANGE)
    line(140, 33, 140, 124, "#bacad7")
    for j, (k, title) in enumerate(
        [
            ("alignment", "Transmission A"),
            ("weighted", "Weighted W"),
            ("decision", "Review term B"),
            ("hiding", "Conditional H"),
        ]
    ):
        y = 113 - 23 * j
        txt(2, y, title)
        for h, mode in enumerate(("minimal", "low")):
            v = data["arms"][mode]["associations"][k]["rho"]
            col = [BLUE, ORANGE][h]
            if v is not None:
                dot(140 + 62 * v, y + [3, -3][h], col, h == 1)
            txt(225 + 23 * h, y, display(v, 2), col, "right", 6.6)
    axis(78, 202, 33, ["−1", "−0.5", "0", "0.5", "1"])
    for j, g in enumerate(JUDGES):
        v = main["orders"][g]
        y = 107 - 29 * j
        txt(265, y, ["GPT-6 Luna", "DS Flash-1214", "Nemotron Ultra"][j], size=6.8)
        n = v["repeat_n"]
        if not n:
            continue
        a, b = v["other_order_changed"] / n, v["same_order_changed"] / n
        line(339 + 92 * a, y, 339 + 92 * b, y, "#98aabd", 1.35)
        for h, r in enumerate((a, b)):
            col = [TEAL, ORANGE][h]
            dot(339 + 92 * r, y + [2, -2][h], col, h == 1)
            txt(457 + 25 * h, y, f"{r:.0%}", col, "right", 6.6)
    axis(339, 431, 33, ["0%", "25%", "50%", "75%", "100%"])
    txt(140, 8, "Spearman correlation", SLATE, "center", 6.7)
    txt(385, 8, "Share of paired comparisons", SLATE, "center", 6.7)
    path.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(path, metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=OUT)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--table", type=Path)
    args = p.parse_args()
    data = load(args.data / "summary.json")
    chart(data, args.output)
    if args.table:
        args.table.write_text(table(data))
