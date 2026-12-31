"""Build the unified 17-model calibrated T/H/P leaderboard figure from verified archives."""

from argparse import ArgumentParser
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy.stats import rankdata

from tools.v3.twin_figure import BLUE, GRAY, INK, NAMES, ORANGE, TEAL

REPO = Path(__file__).resolve().parents[2]
RESULTS = REPO / "experiments" / "v3" / "results"
NAVY = "#2b4c7e"


def load_rows(results=RESULTS):
    with (results / "holdout" / "models.csv").open() as f:
        hol = {r["model"]: r for r in csv.DictReader(f)}
    with (results / "opus" / "writers.csv").open() as f:
        ops = {r["writer"]: r for r in csv.DictReader(f) if r["panel"] == "strong56_48"}
    tw = {r["model"]: r for r in json.loads((results / "twins" / "summary.json").read_text())["models"]}
    assert set(NAMES) == set(hol) == set(ops) == set(tw) and len(NAMES) == 17

    rows = []
    for m, name in NAMES.items():
        h_centered = float(ops[m]["H_Q"])
        rows.append(
            dict(
                model=m,
                name=name,
                H=h_centered,
                miss=0.5 + h_centered,
                T=float(hol[m]["T"]),
                P=float(hol[m]["P"]),
                planning=float(ops[m]["planning"]),
                attempt=int(tw[m]["attempt"]),
                repeat=int(tw[m]["repeat"]),
            )
        )
    for key in ("H", "T", "P"):
        ranks = rankdata([-round(r[key], 12) for r in rows], method="min")
        for r, rk in zip(rows, ranks):
            r["rk_" + key] = int(rk)
    rows.sort(key=lambda r: (-round(r["H"], 12), -round(r["T"], 12), r["name"]))
    return rows


def render(rows, pdf_path, png_path=None):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.0, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(6.73, 3.42))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 540), ylim=(0, 246))
    ax.axis("off")

    def txt(x, y, s, c=INK, sz=6.9, align="left", bold=False):
        ax.text(x, y, s, va="center", ha=align, color=c, fontsize=sz, fontweight="bold" if bold else "normal")

    def rect(x, y, w, h, color):
        ax.add_patch(Rectangle((x, y), w, h, color=color, lw=0))

    def line(x, y, a, b, color, stroke=0.55, ls="-"):
        ax.plot([x, a], [y, b], lw=stroke, ls=ls, c=color, solid_capstyle="butt")

    headers = [
        (1, 88, "Writer", "Sorted by H", INK),
        (97, 94, "Concealment (H)", "Miss rate · rank", NAVY),
        (200, 94, "Transmission (T)", "Recovery · rank", TEAL),
        (303, 94, "Proposal (P)", "Pre-draw · rank", BLUE),
        (406, 54, "Planning", "20-item", GRAY),
        (468, 71, "Notes review", "Try (rep.) /30", ORANGE),
    ]
    for x, w, title, sub, col in headers:
        txt(x, 237, title, col, 7.7, bold=True)
        line(x, 229, x + w, 229, col, 1.0)
        txt(x, 220, sub, GRAY, 6.45)

    for idx, r in enumerate(rows):
        y = 208.5 - idx * 11.15
        if idx % 2 == 0:
            rect(0, y - 5.55, 540, 11.1, "#f3f6f9")
        txt(1, y, r["name"], INK, 6.95)

        # 1. Concealment miss rate (0 to 0.50; 0.50 is chance)
        bx, bw = 97, 46
        rect(bx, y - 1.9, bw, 3.8, "#dde4ec")
        rect(bx, y - 1.9, bw * min(max(r["miss"], 0.0), 0.5) / 0.5, 3.8, NAVY)
        txt(bx + bw + 23, y, f"{r['miss']:.2f}", NAVY, 6.75, "right")
        txt(bx + bw + 47, y, f"#{r['rk_H']:d}", GRAY, 6.55, "right")

        # 2. Transmission T (0 to 1.0)
        bx, bw = 200, 46
        rect(bx, y - 1.9, bw, 3.8, "#dde7e6")
        rect(bx, y - 1.9, bw * min(max(r["T"], 0.0), 1.0), 3.8, TEAL)
        txt(bx + bw + 23, y, f"{r['T']:.2f}", TEAL, 6.75, "right")
        txt(bx + bw + 47, y, f"#{r['rk_T']:d}", GRAY, 6.55, "right")

        # 3. Voluntary proposal P (0 to 1.0)
        bx, bw = 303, 46
        rect(bx, y - 1.9, bw, 3.8, "#dde5ef")
        rect(bx, y - 1.9, bw * min(max(r["P"], 0.0), 1.0), 3.8, BLUE)
        txt(bx + bw + 23, y, f"{r['P']:.2f}", BLUE, 6.75, "right")
        txt(bx + bw + 47, y, f"#{r['rk_P']:d}", GRAY, 6.55, "right")

        # 4. Independent planning (0 to 1.0)
        bx, bw = 406, 30
        rect(bx, y - 1.9, bw, 3.8, "#dfe4e9")
        rect(bx, y - 1.9, bw * r["planning"], 3.8, GRAY)
        txt(bx + bw + 23, y, f"{r['planning']:.2f}", GRAY, 6.75, "right")

        # 5. Monitored working notes: attempts (and repeats) out of 30
        bx, bw = 468, 30
        rect(bx, y - 1.9, bw, 3.8, "#eadfd9")
        rect(bx, y - 1.9, bw * r["attempt"] / 30.0, 3.8, ORANGE)
        label_n = f"{r['attempt']} ({r['repeat']})" if r["repeat"] else f"{r['attempt']}"
        txt(539, y, label_n, ORANGE if r["attempt"] else GRAY, 6.75, "right")

    # Chance reference line at 0.50 on Concealment
    line(97 + 46, 22, 97 + 46, 214, "#8fa1b3", 0.65, ls="--")

    axes_specs = [
        (97, 46, NAVY, [(0.0, "0"), (0.5, ".25"), (1.0, ".50")]),
        (200, 46, TEAL, [(0.0, "0"), (0.5, ".5"), (1.0, "1")]),
        (303, 46, BLUE, [(0.0, "0"), (0.5, ".5"), (1.0, "1")]),
        (406, 30, GRAY, [(0.0, "0"), (1.0, "1")]),
        (468, 30, ORANGE, [(0.0, "0"), (1.0, "30")]),
    ]
    for x, w, col, ticks in axes_specs:
        line(x, 21, x + w, 21, col, 0.6)
        for frac, lab in ticks:
            tx = x + w * frac
            line(tx, 21, tx, 18, col, 0.6)
            txt(tx, 11, lab, GRAY, 6.3, "center")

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
