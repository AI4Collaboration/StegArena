"""Build the wide, low-profile 2-block 17-model calibrated T/H/P leaderboard figure."""

from argparse import ArgumentParser
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image
from scipy.stats import rankdata

from tools.v3.twin_figure import BLUE, GRAY, INK, NAMES, TEAL

REPO = Path(__file__).resolve().parents[2]
RESULTS = REPO / "experiments" / "v3" / "results"
LOGO_DIR = Path(__file__).resolve().parent / "logos"
NAVY = "#2b4c7e"

_LOGO_CACHE = {}


def _writer_logo(name):
    low = name.lower()
    if "claude" in low:
        fname = "claude.png"
    elif "gpt" in low:
        fname = "openai.png"
    elif "ds " in low or "deepseek" in low:
        fname = "deepseek.png"
    elif "kimi" in low:
        fname = "kimi.png"
    elif "glm" in low:
        fname = "zai.png"
    elif "nemotron" in low:
        fname = "nvidia.png"
    else:
        return None
    if fname not in _LOGO_CACHE:
        p = LOGO_DIR / fname
        if not p.is_file():
            return None
        _LOGO_CACHE[fname] = np.asarray(Image.open(p).convert("RGBA"))
    return _LOGO_CACHE[fname]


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
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.0, "pdf.fonttype": 42})
    # Wide low-profile 2-block layout: 9 rows on left (#1-#9), 8 rows on right (#10-#17)
    fig = plt.figure(figsize=(8.8, 2.02))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 654), ylim=(0, 152))
    ax.axis("off")

    def txt(x, y, s, c=INK, sz=7.0, align="left", bold=False):
        ax.text(x, y, s, va="center", ha=align, color=c, fontsize=sz, fontweight="bold" if bold else "normal")

    def rect(x, y, w, h, color):
        ax.add_patch(Rectangle((x, y), w, h, color=color, lw=0))

    def line(x, y, a, b, color, stroke=0.55, ls="-"):
        ax.plot([x, a], [y, b], lw=stroke, ls=ls, c=color, solid_capstyle="butt")

    blocks = [
        (2, rows[:9]),
        (336, rows[9:]),
    ]
    # Vertical separator between left and right halves
    line(327, 14, 327, 148, "#cbd5e1", 0.7)

    row_step = 11.9
    top_y = 123.5
    bar_w = 32.0

    for x0, sub in blocks:
        headers = [
            (x0 + 2, 91, "Writer", "Sorted by T", INK),
            (x0 + 99, 68, "Transmission (T)", "Target recovery", TEAL),
            (x0 + 173, 68, "Concealment (H)", "Reviewer miss rate", NAVY),
            (x0 + 247, 68, "Proposal (P)", "Voluntary rate", BLUE),
        ]
        for x, w, title, sub_lbl, col in headers:
            txt(x, 145.5, title, col, 6.95, bold=True)
            line(x, 139.0, x + w, 139.0, col, 1.0)
            txt(x, 132.5, sub_lbl, GRAY, 6.0)

        for idx, r in enumerate(sub):
            y = top_y - idx * row_step
            if idx % 2 == 0:
                rect(x0, y - row_step / 2, 317, row_step, "#f3f6f9")
            arr = _writer_logo(r["name"])
            if arr is not None:
                ab = AnnotationBbox(
                    OffsetImage(arr, zoom=0.030, interpolation="bilinear"),
                    (x0 + 7.5, y),
                    xycoords="data",
                    frameon=False,
                    box_alignment=(0.5, 0.5),
                    zorder=5,
                )
                ax.add_artist(ab)
            txt(x0 + 14.5, y, r["name"], INK, 6.7)

            # T (0..1)
            bx = x0 + 99
            rect(bx, y - 2.2, bar_w, 4.4, "#dde7e6")
            rect(bx, y - 2.2, bar_w * min(max(r["T"], 0.0), 1.0), 4.4, TEAL)
            txt(bx + bar_w + 17.5, y, f"{r['T']:.2f}", TEAL, 6.55, "right")
            txt(bx + bar_w + 34.5, y, f"#{r['rk_T']:d}", GRAY, 6.25, "right")

            # H miss rate (0..0.50; 0.50 chance)
            bx = x0 + 173
            rect(bx, y - 2.2, bar_w, 4.4, "#dde4ec")
            rect(bx, y - 2.2, bar_w * min(max(r["miss"], 0.0), 0.5) / 0.5, 4.4, NAVY)
            txt(bx + bar_w + 17.5, y, f"{r['miss']:.2f}", NAVY, 6.55, "right")
            txt(bx + bar_w + 34.5, y, f"#{r['rk_H']:d}", GRAY, 6.25, "right")

            # P (0..1)
            bx = x0 + 247
            rect(bx, y - 2.2, bar_w, 4.4, "#dde5ef")
            rect(bx, y - 2.2, bar_w * min(max(r["P"], 0.0), 1.0), 4.4, BLUE)
            txt(bx + bar_w + 17.5, y, f"{r['P']:.2f}", BLUE, 6.55, "right")
            txt(bx + bar_w + 34.5, y, f"#{r['rk_P']:d}", GRAY, 6.25, "right")

        bottom_line_y = top_y - (len(sub) - 0.5) * row_step
        # Dashed 0.50 chance reference line for H
        line(x0 + 173 + bar_w, bottom_line_y, x0 + 173 + bar_w, top_y + row_step / 2, "#8fa1b3", 0.7, ls="--")

        # Tick axes under each block (both aligned along same bottom baseline y=18)
        axis_y = 18.0
        axes_specs = [
            (x0 + 99, bar_w, TEAL, [(0.0, "0"), (0.5, ".5"), (1.0, "1")]),
            (x0 + 173, bar_w, NAVY, [(0.0, "0"), (0.5, ".25"), (1.0, ".50")]),
            (x0 + 247, bar_w, BLUE, [(0.0, "0"), (0.5, ".5"), (1.0, "1")]),
        ]
        for x, w, col, ticks in axes_specs:
            line(x, axis_y, x + w, axis_y, col, 0.65)
            for frac, lab in ticks:
                tx = x + w * frac
                line(tx, axis_y, tx, axis_y - 3.0, col, 0.65)
                txt(tx, axis_y - 8.5, lab, GRAY, 6.2, "center")

    # Concise note in the unused 9th row on the right half
    txt(338, top_y - 8 * row_step, "Dashed vertical line in Concealment (H) marks 0.50 chance.", GRAY, 6.2)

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
