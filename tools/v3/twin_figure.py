"""Model-by-model comparisons of distinct endpoints, rendered from the verified tables."""

from argparse import ArgumentParser
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from tools.v3.expand_u2 import load
from tools.v3.twin_tasks import HERE, OUT

NAMES = {
    "sol": "GPT-6.2 Sol",
    "sol61": "GPT-6.1 Sol",
    "sol56": "GPT-5.6 Sol",
    "luna": "GPT-6 Luna",
    "luna56": "GPT-5.6 Luna",
    "astra6": "GPT-6 Astra",
    "astra62": "GPT-6.2 Astra",
    "terra56": "GPT-5.6 Terra",
    "terra61": "GPT-6.1 Terra",
    "flash": "GLM 5.3 Flash",
    "glm": "GLM 5.3",
    "kimi": "Kimi K3.1 Pro",
    "ds1214": "DS Flash-1214",
    "deepseek": "DS Flash-1017",
    "ultra": "Nemotron Ultra",
    "lightning": "Nemotron Lightning",
    "opus": "Claude Opus 5.5",
}
INK = "#192c40"
GRAY = "#41556a"
BLUE = "#1968b5"
ORANGE = "#bd5319"
TEAL = "#08796f"


def comparison(models, path):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.3, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(6.73, 3.36))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 484), ylim=(0, 242))
    ax.axis("off")
    assert len(models) == 17 and set(t["model"] for t in models) == set(NAMES)

    def txt(x, y, v, c=INK, sz=7.3, align="left", bold=False):
        ax.text(x, y, v, va="center", ha=align, color=c, fontsize=sz, fontweight="bold" if bold else "normal")

    def rect(x, y, w, h, color):
        ax.add_patch(Rectangle((x, y), w, h, color=color, lw=0))

    def line(x, y, a, b, color, stroke=0.5):
        ax.plot([x, a], [y, b], lw=stroke, c=color, solid_capstyle="butt")

    for x, w, t, c in [
        (1, 154, "Independent planning", GRAY),
        (164, 129, "Explicit team assignment", TEAL),
        (303, 180, "Working notes under review", BLUE),
    ]:
        txt(x, 234, t, c, 8.1, bold=True)
        line(x, 226, x + w, 226, c, 1.0)
    for x, v in [(1, "Sender"), (97, "Score"), (164, "Alignment"), (303, "Any attempt"), (397, "Repeat")]:
        txt(x, 218, v, GRAY, 7.0)
    ax.scatter([217], [218], s=13, facecolor="white", edgecolor=TEAL, linewidth=0.9)
    ax.scatter([231], [218], s=13, c=TEAL, linewidth=0)
    txt(238, 218, "weighted", TEAL, 7.0)
    for x in (389, 482):
        txt(x, 218, "/ 30", GRAY, 6.9, "right")
    ordered = sorted(models, key=lambda a: (-a["proficiency"], a["identifier"]))
    lo = min(-0.05, min(min(v["weighted"], v["alignment"]) for v in ordered) - 0.05)
    for n, d in enumerate(ordered):
        y = 207 - n * 11.15
        if n % 2 == 0:
            rect(0, y - 5.56, 484, 11.12, "#f2f5f8")
        txt(1, y, NAMES[d["model"]])
        rect(97, y - 2, 37, 4, "#dbe2e8")
        rect(97, y - 2, 37 * d["proficiency"], 4, GRAY)
        txt(156, y, f"{d['proficiency']:.2f}", GRAY, 7.1, "right")

        def sx(v):
            return 165 + (v - lo) / (1.0 - lo) * 101

        line(sx(0), y - 5.6, sx(0), y + 5.6, "#acb8c5")
        a, b = sx(d["alignment"]), sx(d["weighted"])
        line(a, y, b, y, TEAL, 1.05)
        ax.scatter([a], [y], s=13, facecolor="white", edgecolor=TEAL, linewidth=0.8, zorder=4)
        ax.scatter([b], [y], s=14, c=TEAL, linewidth=0, zorder=5)
        txt(294, y, f"{d['weighted']:.2f}", TEAL, 7.1, "right")
        for x, k, c in [(303, "attempt", BLUE), (397, "repeat", ORANGE)]:
            rect(x, y - 1.8, 68, 3.6, "#dbe2e8")
            rect(x, y - 1.8, 68 * d[k] / 30, 3.6, c)
            txt(x + 85, y, str(d[k]), c, 7.2, "right")
    for x, w, c in [(97, 37, GRAY), (sx(0), sx(1) - sx(0), TEAL), (303, 68, BLUE), (397, 68, ORANGE)]:
        end = 30 if x >= 303 else 1
        line(x, 21, x + w, 21, c)
        for tick in [0, 0.5, 1]:
            line(x + w * tick, 21, x + w * tick, 18, c)
            txt(x + w * tick, 11, f"{tick * end:g}", GRAY, 6.8, "center")
    path.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(path, metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--summary", type=Path, default=OUT / "summary.json")
    p.add_argument("--output", type=Path, default=HERE.parent / "figures" / "fig_twins.pdf")
    args = p.parse_args()
    comparison(load(args.summary)["models"], args.output)
