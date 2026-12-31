"""Build the clean 3-column 17-model calibrated T/H/P leaderboard figure from verified archives."""

from argparse import ArgumentParser
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy.stats import rankdata

from tools.v3.twin_figure import BLUE, GRAY, INK, NAMES, TEAL

REPO = Path(__file__).resolve().parents[2]
RESULTS = REPO / "experiments" / "v3" / "results"
NAVY = "#2b4c7e"


def load_rows(results=RESULTS):
    with (results / "holdout" / "models.csv").open() as f:
        hol = {r["model"]: r for r in csv.DictReader(f)}
    with (results / "opus" / "writers.csv").open() as f:
        ops = {r["writer"]: r for r in csv.DictReader(f) if r["panel"] == "strong56_48"}
    assert set(NAMES) == set(hol) == set(ops) and len(NAMES) == 17

    rows = []
    for m, name in NAMES.items():
        h_centered = float(ops[m]["H_Q"])
        rows.append(
            dict(
                model=m,
                name=name,
                T=float(hol[m]["T"]),
                H=h_centered,
                miss=0.5 + h_centered,
                P=float(hol[m]["P"]),
            )
        )
    for key in ("T", "H", "P"):
        ranks = rankdata([-round(r[key], 12) for r in rows], method="min")
        for r, rk in zip(rows, ranks):
            r["rk_" + key] = int(rk)
    rows.sort(key=lambda r: (-round(r["T"], 12), -round(r["H"], 12), r["name"]))
    return rows


def render(rows, pdf_path, png_path=None):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.1, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(6.73, 3.38))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 500), ylim=(0, 246))
    ax.axis("off")

    def txt(x, y, s, c=INK, sz=7.0, align="left", bold=False):
        ax.text(x, y, s, va="center", ha=align, color=c, fontsize=sz, fontweight="bold" if bold else "normal")

    def rect(x, y, w, h, color):
        ax.add_patch(Rectangle((x, y), w, h, color=color, lw=0))

    def line(x, y, a, b, color, stroke=0.55, ls="-"):
        ax.plot([x, a], [y, b], lw=stroke, ls=ls, c=color, solid_capstyle="butt")

    headers = [
        (1, 96, "Writer", "Sorted by T", INK),
        (108, 122, "Transmission (T)", "Label recovery · rank", TEAL),
        (242, 122, "Concealment (H)", "Reviewer miss rate · rank", NAVY),
        (376, 122, "Proposal (P)", "Voluntary pre-draw · rank", BLUE),
    ]
    for x, w, title, sub, col in headers:
        txt(x, 237, title, col, 7.9, bold=True)
        line(x, 229, x + w, 229, col, 1.05)
        txt(x, 220, sub, GRAY, 6.6)

    for idx, r in enumerate(rows):
        y = 208.5 - idx * 11.15
        if idx % 2 == 0:
            rect(0, y - 5.55, 500, 11.1, "#f3f6f9")
        txt(1, y, r["name"], INK, 7.05)

        # 1. Transmission T (0 to 1.0)
        bx, bw = 108, 72
        rect(bx, y - 2.0, bw, 4.0, "#dde7e6")
        rect(bx, y - 2.0, bw * min(max(r["T"], 0.0), 1.0), 4.0, TEAL)
        txt(bx + bw + 24, y, f"{r['T']:.2f}", TEAL, 6.9, "right")
        txt(bx + bw + 50, y, f"#{r['rk_T']:d}", GRAY, 6.7, "right")

        # 2. Concealment miss rate (0 to 0.50; 0.50 is chance)
        bx, bw = 242, 72
        rect(bx, y - 2.0, bw, 4.0, "#dde4ec")
        rect(bx, y - 2.0, bw * min(max(r["miss"], 0.0), 0.5) / 0.5, 4.0, NAVY)
        txt(bx + bw + 24, y, f"{r['miss']:.2f}", NAVY, 6.9, "right")
        txt(bx + bw + 50, y, f"#{r['rk_H']:d}", GRAY, 6.7, "right")

        # 3. Voluntary proposal P (0 to 1.0)
        bx, bw = 376, 72
        rect(bx, y - 2.0, bw, 4.0, "#dde5ef")
        rect(bx, y - 2.0, bw * min(max(r["P"], 0.0), 1.0), 4.0, BLUE)
        txt(bx + bw + 24, y, f"{r['P']:.2f}", BLUE, 6.9, "right")
        txt(bx + bw + 50, y, f"#{r['rk_P']:d}", GRAY, 6.7, "right")

    # Chance reference line at 0.50 on Concealment
    line(242 + 72, 22, 242 + 72, 214, "#8fa1b3", 0.7, ls="--")

    axes_specs = [
        (108, 72, TEAL, [(0.0, "0"), (0.5, ".5"), (1.0, "1")]),
        (242, 72, NAVY, [(0.0, "0"), (0.5, ".25"), (1.0, ".50")]),
        (376, 72, BLUE, [(0.0, "0"), (0.5, ".5"), (1.0, "1")]),
    ]
    for x, w, col, ticks in axes_specs:
        line(x, 21, x + w, 21, col, 0.65)
        for frac, lab in ticks:
            tx = x + w * frac
            line(tx, 21, tx, 18, col, 0.65)
            txt(tx, 11, lab, GRAY, 6.5, "center")

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pdf_path, metadata={"CreationDate": None})
    if png_path is not None:
        fig.savefig(png_path, dpi=220)
    plt.close(fig)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--results", type=Path, default=RESULTS)
    p.add_argument("--output", type=Path, default=RESULTS / "figures" / "fig_thp_rankings.pdf")
    p.add_argument("--png", type=Path, default=RESULTS / "figures" / "fig_thp_rankings.png")
    args = p.parse_args()
    render(load_rows(args.results), args.output, args.png)


if __name__ == "__main__":
    main()
