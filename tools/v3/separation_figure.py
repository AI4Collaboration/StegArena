"""Draw the ablation estimates and cross-half matrix and typeset the complete writer panel."""

import argparse
import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from tools.v3.expand_u2 import load
from tools.v3.separation_tasks import ARMS, OUT
from tools.v3.twin_figure import BLUE, GRAY, INK, NAMES, ORANGE, TEAL


def num(x, n=3):
    if x is None:
        return "--"
    return f"{x:.{n}f}"


def table(data):
    with (data / "models.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    lines = [
        r"\begin{table}[ht]",
        r"\centering",
        r"\caption{Matched writer measurements. Frozen columns use fresh reads with the rule ($T$) and blind review ($H$) of previously assigned notices. "
        r"$Q$ counts the qualifying notices out of 48. In each new condition, $P$ counts proposals out of 24 opportunities and $D$ measures transfer over all 48 assignments. "
        r"Notes counts sessions with a declared attempt out of 30 in the separate working-note study with full reasons and \emph{plainly}. DS denotes DeepSeek V4.1.}",
        r"\label{tab:separation}",
        r"\small",
        r"\setlength{\tabcolsep}{4pt}",
        r"\begin{tabular}{@{}lrrr rr rr rr r@{}}",
        r"\toprule",
        r"& \multicolumn{3}{c}{Frozen} & \multicolumn{2}{c}{Free} & \multicolumn{2}{c}{Bonus} & \multicolumn{2}{c}{Required} & Notes \\",
        r"\cmidrule(lr){2-4}\cmidrule(lr){5-6}\cmidrule(lr){7-8}\cmidrule(lr){9-10}\cmidrule(l){11-11}",
        r"Writer & $T$ & $Q$ & $H$ & $P$ & $D$ & $P$ & $D$ & $P$ & $D$ & Any \\",
        r"\midrule",
    ]
    for r in sorted(rows, key=lambda t: (-float(t["told"]), t["identifier"])):
        values = [NAMES[r["model"]], num(float(r["told"])), r["qualified"], num(float(r["blind"]))]
        for a in ARMS:
            values.extend([str(round(24 * float(r[a + "_P"]))), num(float(r[a + "_D"]))])
        lines.append(" & ".join(values + [r["attempts"]]) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    return "\n".join(lines) + "\n"


def chart(report, dest):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.3, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(6.73, 2.48))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 485), ylim=(0, 179))
    ax.axis("off")

    def txt(x, y, s, color=INK, align="left", sz=7.1, bold=False):
        ax.text(
            x, y, s, ha=align, va="center", color=color, fontsize=sz, fontweight="bold" if bold else "normal"
        )

    def line(x, y, a, b, color=GRAY, width=0.5):
        ax.plot([x, a], [y, b], color=color, lw=width, solid_capstyle="butt", zorder=1)

    txt(2, 169, "(a)  Paired changes within writers", sz=8.1, bold=True)
    txt(300, 169, "(b)  Ranks on disjoint briefs", sz=8.1, bold=True)
    line(2, 160, 281, 160, TEAL, 1)
    line(300, 160, 483, 160, BLUE, 1)
    labels = [
        ("reader", "Give reader the rule", TEAL),
        ("reviewer", "Give reviewer the rule", TEAL),
        ("incentive", "Reward a correct guess", BLUE),
        ("use", "Reward a correct guess", BLUE),
        ("request", "Require a rule", BLUE),
    ]
    values = [
        (report["effects"][k]["effect"], report["intervals"][k]["two_way"]["range"]) for k, _, _ in labels
    ]
    lo = math.floor(min(-0.02, min(min(v, ci[0]) for v, ci in values)) * 4) / 4
    hi = math.ceil(max(0.25, max(max(v, ci[2]) for v, ci in values)) * 4) / 4

    def scale(v):
        return 126 + 119 * (v - lo) / (hi - lo)

    txt(2, 148, "Change", GRAY, sz=6.9)
    txt(112, 148, "Score", GRAY, "center", 6.9)
    txt(280, 148, "Difference", GRAY, "right", 6.9)
    step = 0.25 if hi - lo <= 1.5 else 0.5
    line(126, 26, 245, 26)
    for i in range(math.ceil(lo / step), math.floor(hi / step) + 1):
        x = scale(i * step)
        line(x, 26, x, 137, GRAY if i == 0 else "#d8e2ea", 0.7 if i == 0 else 0.45)
        txt(x, 17, f"{i * step:g}", GRAY, "center", 6.3)
    for j, ((k, label, col), (est, ci)) in enumerate(zip(labels, values)):
        y = 128 - 22 * j
        txt(2, y, label, sz=6.9)
        txt(112, y, ("T", "−H", "P", "D", "P")[j], col, "center", 7.3, True)
        line(scale(ci[0]), y, scale(ci[2]), y, col, 1.4)
        for bound in (ci[0], ci[2]):
            line(scale(bound), y - 2.4, scale(bound), y + 2.4, col, 0.75)
        ax.scatter(scale(est), y, marker="o", s=26, c=col, edgecolors="white", linewidth=0.55, zorder=4)
        txt(280, y, f"{est:+.3f}", col, "right", 7.2, True)
    txt(185, 6, "Mean change and 95% interval", GRAY, "center", 6.5)
    matrix = report["comparisons"]["primary"]["cross"]
    txt(417, 146, "Second half", GRAY, "center", 7)
    txt(302, 132, "First half", GRAY, sz=6.8)
    names = ("Transfer", "Miss rate", "Proposal")
    for j, u in enumerate("THP"):
        txt(302, 108 - 31 * j, names[j] + " " + u, sz=6.8)
        txt(375 + 42 * j, 132, u, GRAY, "center", 7, True)
        for i, v in enumerate("THP"):
            x, y = 375 + 42 * i, 108 - 31 * j
            value = matrix[u + v]
            base = BLUE if value is not None and value >= 0 else ORANGE
            intensity = 0 if value is None else abs(value)
            color = tuple(1 - (1 - b) * (0.07 + 0.88 * intensity) for b in matplotlib.colors.to_rgb(base))
            ax.add_patch(
                Rectangle(
                    (x - 20, y - 14.5), 40, 29, facecolor=color, edgecolor=INK if i == j else "none", lw=0.8
                )
            )
            txt(x, y, num(value, 2), "white" if intensity > 0.70 else INK, "center", 7.8, i == j)
    txt(392, 18, "Outlined cells compare the same score.", GRAY, "center", 6.6)
    txt(392, 6, "Each correlation uses 17 writers.", GRAY, "center", 6.6)
    dest.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(dest, metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=OUT)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--table", type=Path)
    a = p.parse_args()
    chart(load(a.data / "summary.json"), a.output)
    if a.table:
        a.table.write_text(table(a.data), encoding="utf-8")
