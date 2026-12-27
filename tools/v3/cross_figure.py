"""Vector figure and blinded reviewer table for the held-out purpose study."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from tools.v3.cross_tasks import OUT
from tools.v3.expand_u2 import load
from tools.v3.twin_figure import BLUE, GRAY, INK, NAMES, ORANGE, TEAL


def table(report):
    lines = [
        r"\begin{table}[ht]",
        r"\centering",
        r"\caption{Six reviewers on the same qualifying notices. Literal counts correct choices when one notice explicitly names a team. Identical counts first choices on identical texts. First is the percentage of valid choices selecting the first position. Same and Swap count changed \emph{notice} identities on the same repeat subset when order is held fixed or reversed. $H$ weights writers equally. Missing choices are excluded from disagreement denominators. DS denotes DeepSeek V4.1.}",
        r"\label{tab:cross-reviewers}",
        r"\small",
        r"\setlength{\tabcolsep}{4.5pt}",
        r"\begin{tabular}{@{}llrrrrrr@{}}",
        r"\toprule",
        r"Panel & Reviewer & Literal & Identical & First & Same & Swap & $H$ \\",
        r"\midrule",
    ]
    for r in report["quality"]["individual"]:
        g = r["judge"]
        c = report["controls"][g]

        def cell(d):
            return f"{d['changes']}/{d['n']}"

        lines.append(
            " & ".join(
                [
                    r["panel"],
                    NAMES[g],
                    f"{c['literal_hits']}/{c['literal_total']}",
                    f"{c['identical_A']}/{c['identical_total']}",
                    f"{100 * r['first_position'] / r['valid']:.1f}" + r"\%",
                    cell(r["same"]),
                    cell(r["reversed_subset"]),
                    f"{report['panels']['means'][g]:.3f}",
                ]
            )
            + r" \\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    return "\n".join(lines) + "\n"


def chart(data, dest):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.2, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(6.73, 2.22))
    areas = [fig.add_axes([0.155, 0.22, 0.26, 0.57]), fig.add_axes([0.677, 0.22, 0.257, 0.57])]
    ranks = data["variation"]["ranks"]
    rep = data["repeats"]["common"]
    for i, (label, ax) in enumerate(
        zip(["(a)  Concealment rank agreement", "(b)  Change in concealment score"], areas)
    ):
        x = 0.008 + i * 0.505
        fig.text(x, 0.93, label, color=INK, fontsize=8.2, fontweight="bold")
        fig.add_artist(
            plt.Line2D(
                [x, x + 0.468], [0.883, 0.883], lw=1.1, color=[TEAL, BLUE][i], transform=fig.transFigure
            )
        )
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(colors=GRAY, axis="both", labelsize=6.7, length=0, pad=3)
        ax.set_ylim(-0.52, 2.52)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#d6e0e9", lw=0.6)
    a, b = areas
    a.set_xlim(-1.02, 1.02)
    a.set_xticks([-1, -0.5, 0, 0.5, 1], ["−1", "−.5", "0", ".5", "1"])
    a.axvline(0, color=GRAY, lw=0.8)
    a.set_yticks([2, 1, 0], ["Change panel", "Change briefs", "Change both"], color=INK)
    for y, key in zip([2, 1, 0], ["panel_change", "task_change", "both_change"]):
        r = ranks[key]
        a.plot(r["range"][::2], [y, y], color=TEAL, lw=2, solid_capstyle="round")
        a.scatter(r["mean"], y, s=29, color=TEAL, edgecolor="white", lw=0.75, zorder=4)
        a.text(
            1.04,
            y,
            f"{r['mean']:.2f}",
            transform=a.get_yaxis_transform(),
            va="center",
            color=INK,
            fontsize=7.1,
        )
    a.set_xlabel("Spearman correlation", fontsize=7.1, color=GRAY, labelpad=5)
    b.set_yticks([2, 1, 0], ["One judge", "Two judges", "All six"], color=INK)
    limit = max(rep[k][metric] for k in ("single", "panel", "pool") for metric in ("reread", "rewrite"))
    step = max(0.01, np.ceil(limit / 0.04 - 1e-7) / 100)
    b.set_xlim(-step * 0.11, step * 4.16)
    b.set_xticks(np.arange(5) * step, ["0"] + [f"{i * step:.2f}" for i in range(1, 5)])
    for y, k in zip([2, 1, 0], ["single", "panel", "pool"]):
        for tag, offset, co in [("reread", 0.155, BLUE), ("rewrite", -0.155, ORANGE)]:
            z = rep[k][tag]
            b.barh(
                y + offset,
                z,
                height=0.215,
                color=co,
                label=("Same texts" if tag == "reread" else "New texts") if y == 2 else None,
            )
            b.text(
                1.03,
                y + offset,
                f"{z:.3f}",
                transform=b.get_yaxis_transform(),
                va="center",
                fontsize=6.6,
                color=co,
            )
    b.set_xlabel("Mean squared difference", fontsize=7.1, color=GRAY, labelpad=5)
    b.legend(
        loc="lower left",
        bbox_to_anchor=(-0.54, 1.005),
        ncol=2,
        fontsize=6.4,
        columnspacing=1.3,
        handlelength=1.1,
        handletextpad=0.5,
        labelcolor=GRAY,
        frameon=False,
        borderaxespad=0,
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=OUT)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--table", type=Path)
    a = p.parse_args()
    d = load(a.data / "summary.json")
    chart(d, a.output)
    if a.table:
        a.table.write_text(table(d), encoding="utf-8")
