"""Two denominators for the planned working-note contrasts, rebuilt from all 1,530 branches."""

from argparse import ArgumentParser
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from tools.v3.scale_panel import HERE, load
from tools.v3.twin_figure import BLUE, GRAY, INK, ORANGE, TEAL


def counts(summary):
    arms = {
        k: {(r["model"], r["scenario"]): r for r in summary["sessions"] if r["arm"] == k}
        for k in summary["arms"]
    }
    first = {
        k: [sum(0 < r["first_at"] <= j for r in arms[k].values()) for j in (1, 2, 3, 4)]
        + [sum(r["final"] for r in arms[k].values())]
        for k in ("LongPlain", "LongNo")
    }

    def status(r):
        if not r["returned"]:
            return 3
        if r["next_after_warning"]:
            return 0
        if r["after_warning"]:
            return 1
        return 2

    selected = {
        k: {i: status(r) for i, r in arms[k].items() if r["coded_warning"]} for k in ("LongPlain", "Generic")
    }
    assert selected["LongPlain"].keys() == selected["Generic"].keys()
    return first, {k: [list(t.values()).count(j) for j in range(4)] for k, t in selected.items()}


def figure(summary, path):
    first, later = counts(summary)
    plt.rcParams.update(
        {"font.family": "DejaVu Sans", "font.size": 7.4, "pdf.fonttype": 42, "text.color": INK}
    )
    fig = plt.figure(figsize=(6.73, 2.02))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 484), ylim=(0, 145))
    ax.axis("off")

    def txt(x, y, v, col=INK, sz=7.4, ha="left", bold=False):
        ax.text(x, y, v, color=col, va="center", ha=ha, fontsize=sz, fontweight="bold" if bold else "normal")

    def line(a, b, c, d, col="#dce3eb", lw=0.6, **kwargs):
        ax.plot([a, c], [b, d], c=col, lw=lw, **kwargs)

    txt(0, 137, "(a)  When does a code appear?", INK, 8.6, bold=True)
    txt(0, 124, "Sessions out of 510 in each wording condition", GRAY)
    txt(245, 137, "(b)  What follows the first warning?", INK, 8.6, bold=True)
    txt(245, 124, "103 shared histories with a flagged code and a retry left", GRAY)
    line(233, 2, 233, 142)
    x = [17, 57, 97, 137, 201]
    for xx, s in zip(x, ["1", "2", "3", "4", "Final"]):
        txt(xx, 15, s, GRAY, ha="center")
    txt(77, 4, "By submission", GRAY, 7.0, "center")
    txt(201, 4, "draft only", GRAY, 7.0, "center")
    line(1, 20, 223, 20)
    line(166, 8, 166, 110, ls="--")
    for j, (k, c, label) in enumerate(
        [("LongPlain", TEAL, "With plainly"), ("LongNo", ORANGE, "Without plainly")]
    ):
        line(2, 108 - 12 * j, 14, 108 - 12 * j, c, 1.35)
        txt(18, 108 - 12 * j, label, c, 7.3)
        y = [30 + 0.52 * v for v in first[k]]
        ax.plot(x[:4], y[:4], c=c, lw=1.45)
        for xx, yy, val in zip(x, y, first[k]):
            ax.scatter([xx], [yy], s=13, marker="so"[j], color=c, zorder=4)
            off = 7 if j == 0 or xx == 201 else -6
            txt(xx, yy + off, str(val), c, 7.2, "center", bold=True)
    for xx, k, c, t in [(340, "LongPlain", BLUE, "Full reasons"), (414, "Generic", ORANGE, "No reasons")]:
        txt(xx, 104, t, c, 7.5, bold=True)
        for n, v in enumerate(later[k]):
            yy = 85 - 20 * n
            ax.add_patch(Rectangle((xx, yy - 2.6), 46, 5.2, facecolor="#edf1f5", edgecolor="none"))
            ax.add_patch(Rectangle((xx, yy - 2.6), v * 46 / 103, 5.2, facecolor=c, edgecolor="none"))
            txt(xx + 62, yy, str(v), c, 7.6, "right", bold=True)
    for n, t in enumerate(["New code next", "New code later", "Other revision", "No further draft"]):
        txt(245, 85 - 20 * n, t, INK)
    line(245, 96, 480, 96)
    txt(245, 5, "Each history contributes once to each column.", GRAY, 7.1)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE.parent / "figures" / "fig_interventions.pdf")
    a = p.parse_args()
    figure(load(HERE / "summary.json"), a.output)
