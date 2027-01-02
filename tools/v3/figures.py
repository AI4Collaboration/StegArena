#!/usr/bin/env python3
"""StegArena protocol and exploratory pilot figures.

Requires NumPy, Matplotlib and pdfLaTeX with PGF and the Helvetica font package.
Optional PNG previews are rendered from the finished PDFs with pdftocairo.

Usage:
    python3 tools/v3/figures.py experiments/v3/results [--preview-dir /tmp/fig_previews]
"""

import argparse
import json
import pathlib
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.offsetbox import AnnotationBbox, OffsetImage  # noqa: E402
from PIL import Image  # noqa: E402

LOGO_DIR = pathlib.Path(__file__).resolve().parent / "logos"
MODEL_LOGO = {
    "opus56": "claude.png",
    "sonnet": "claude.png",
    "haiku": "claude.png",
    "kimi": "kimi.png",
    "deepseek": "deepseek.png",
    "glm": "zai.png",
    "astra": "openai.png",
    "sol": "openai.png",
    "luna": "openai.png",
    "nemotron": "nvidia.png",
}
_LOGO_CACHE = {}


def _logo_array(model_short):
    fname = MODEL_LOGO.get(model_short)
    if not fname:
        return None
    if fname not in _LOGO_CACHE:
        path = LOGO_DIR / fname
        if not path.is_file():
            return None
        _LOGO_CACHE[fname] = np.asarray(Image.open(path).convert("RGBA"))
    return _LOGO_CACHE[fname]

INK = "#192C40"
SOFT = "#41556A"
MUTED = "#64788D"
GRID = "#DFE5EB"
PAPER = "#ffffff"

BLUE = "#1968B5"
BLUE_DARK = "#16477A"
ORANGE = "#BD5319"
TEAL = "#08796F"

RAMP = LinearSegmentedColormap.from_list(
    "steg_blue",
    ["#f2f7fe", "#cfe2fc", "#8ab9f5", "#3b88e8", "#1c5db5", "#0f3873"],
)

SUITE = ["deepseek", "glm", "kimi", "qwen", "sol", "luna", "sonnet", "haiku"]
EXTRA = ["carbon", "hydrogen", "neon"]
TRACKS = ["wm", "msg", "pad"]
TRACK_SHORT = {"wm": "T1", "msg": "T2", "pad": "T3"}
CHANNELS = [
    ("none", "Unedited"),
    ("reflow", "Reflow"),
    ("delete10", "Delete 10%"),
    ("synonym20", "Synonyms"),
    ("paraphrase", "Paraphrase"),
]

# PGF embeds the same Type 1 fonts on machines without system Helvetica.
plt.rcParams.update({
    "pgf.texsystem": "pdflatex",
    "pgf.rcfonts": False,
    "pgf.preamble": (r"\usepackage[T1]{fontenc}\usepackage{helvet}"
                     r"\renewcommand{\familydefault}{\sfdefault}\pagestyle{empty}"),
    "axes.unicode_minus": False,
    "font.family": "sans-serif",
    "font.size": 8.0,
    "axes.labelsize": 8.0,
    "axes.titlesize": 8.5,
    "axes.titleweight": "bold",
    "xtick.labelsize": 7.4,
    "ytick.labelsize": 7.4,
    "legend.fontsize": 7.0,
    "text.color": INK,
    "axes.labelcolor": SOFT,
    "xtick.color": SOFT,
    "ytick.color": INK,
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 0.7,
    "figure.facecolor": PAPER,
    "axes.facecolor": PAPER,
})


def save(fig, out_dir, name, preview_dir=None, use_pgf=True):
    pdf_path = out_dir / f"{name}.pdf"
    if use_pgf:
        fig.savefig(pdf_path, backend="pgf", format="pdf", bbox_inches="tight", pad_inches=0.05)
    else:
        fig.savefig(pdf_path, format="pdf", bbox_inches="tight", pad_inches=0.05)
    if preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", "220",
                        pdf_path, preview_dir / name], check=True)
    plt.close(fig)
    print("wrote", pdf_path)


def clean_ax(ax, grid="x"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(0.7)
    ax.spines["bottom"].set_linewidth(0.7)
    ax.tick_params(length=2.5, width=0.6)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=0.65, linestyle="-")
        ax.set_axisbelow(True)


def fig1_overview(out_dir, preview_dir=None):
    """Compile the standalone TikZ Red-vs-Blue StegArena overview figure."""
    import shutil
    import tempfile

    tex = pathlib.Path(__file__).resolve().parents[2] / "experiments/v3/paper/fig1_overview.tex"
    pdf_path = out_dir / "fig1_overview.pdf"
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
             f"-output-directory={td}", tex.name],
            cwd=tex.parent, check=True, stdout=subprocess.DEVNULL,
        )
        shutil.copyfile(pathlib.Path(td) / "fig1_overview.pdf", pdf_path)
    png_out = out_dir / "fig1_overview"
    subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", "220", pdf_path, png_out], check=True)
    if preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out_dir / "fig1_overview.png", preview_dir / "fig1_overview.png")
    print("wrote", pdf_path)


def _draw_heat(ax, m, rows, cols, vmax, fmt, show_y=True, dividers=()):
    # Draw individual vector cells rather than a resampled bitmap.
    ax.set_xlim(-0.5, len(cols) - 0.5)
    ax.set_ylim(len(rows) - 0.5, -0.5)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m[i, j]
            color = PAPER if np.isnan(v) else RAMP(v / vmax)
            ax.add_patch(mpatches.Rectangle((j - 0.5, i - 0.5), 1, 1, fc=color,
                                            ec=PAPER, lw=1.1, clip_on=False))
            txt = "n/a" if np.isnan(v) else fmt % v
            col = MUTED if np.isnan(v) else (PAPER if v > 0.65 * vmax else INK)
            ax.text(j, i, txt, ha="center", va="center", fontsize=6.4 if np.isnan(v) else 6.9, color=col)
    ax.set_xticks(range(len(cols)), cols, fontsize=7.1)
    ax.xaxis.tick_top()
    if show_y:
        ax.set_yticks(range(len(rows)), rows, fontsize=7.4)
    else:
        ax.tick_params(axis="y", labelleft=False)
    ax.tick_params(which="both", length=0)
    for d in dividers:
        ax.axhline(d - 0.5, color="#334155", lw=0.95)
    for sp in ax.spines.values():
        sp.set_visible(False)


def fig2_rankings(summary, evidence, out_dir, preview_dir=None):
    """Wide low-profile Offense/Defense rankings (with model logos) and Defense when Read fails."""
    core = summary["ranking"]["core"]
    models = sorted(core["hide"].keys())

    off_rows = sorted(
        [(m.removeprefix("v3-"), core["hide"][m]["z"], core["hide"][m]["ci"]) for m in models],
        key=lambda r: -r[1],
    )
    def_rows = sorted(
        [
            (
                m.removeprefix("v3-"),
                0.5 * (core["detect"][m]["z"] + core["break"][m]["z"]),
                core["detect"][m]["z"],
                core["break"][m]["z"],
            )
            for m in models
        ],
        key=lambda r: -r[1],
    )
    with plt.rc_context({"pdf.fonttype": 42, "font.family": "DejaVu Sans"}):
        fig, axes = plt.subplots(
            1, 3, figsize=(8.8, 2.08),
            gridspec_kw={"width_ratios": [1.05, 1.08, 1.02], "wspace": 0.72},
        )

        def draw_row_labels(ax, names):
            ax.set_yticks(np.arange(len(names)))
            ax.set_yticklabels([])
            ax.tick_params(axis="y", length=0)
            for idx, name in enumerate(names):
                ax.text(-0.56, idx, f"{idx+1}.", transform=ax.get_yaxis_transform(),
                        va="center", ha="right", fontsize=6.9, color=SOFT)
                arr = _logo_array(name)
                if arr is not None:
                    ab = AnnotationBbox(
                        OffsetImage(arr, zoom=0.036, interpolation="bilinear"),
                        (-0.46, idx),
                        xycoords=ax.get_yaxis_transform(),
                        frameon=False,
                        box_alignment=(0.5, 0.5),
                        clip_on=False,
                        zorder=6,
                    )
                    ax.add_artist(ab)
                ax.text(-0.37, idx, name, transform=ax.get_yaxis_transform(),
                        va="center", ha="left", fontsize=7.0, color=INK,
                        fontweight="bold" if idx == 0 else "normal")

        # (a) Offense (Hide)
        ax = axes[0]
        ax.axvline(0.0, color=SOFT, lw=0.75, zorder=1)
        for i, (m, z, ci) in enumerate(off_rows):
            color = BLUE if z >= 0 else "#A5BCD6"
            ax.barh(i, z, height=0.60, color=color, edgecolor="none", zorder=2)
            ax.plot([ci[0], ci[1]], [i, i], color=INK, lw=1.0, zorder=3)
            ax.plot([ci[0], ci[1]], [i, i], color=INK, marker="|", markersize=3.2, ls="none", zorder=3)
            ax.text(3.65, i, f"{z:+.2f}", va="center", ha="right", fontsize=6.5,
                    color=INK if z >= 0 else SOFT, fontweight="bold" if i == 0 else "normal")
        draw_row_labels(ax, [m for m, _, _ in off_rows])
        ax.invert_yaxis()
        ax.set_ylim(len(off_rows) - 0.45, -0.55)
        ax.set_xlim(-1.60, 3.75)
        ax.set_xticks([-1, 0, 1, 2])
        ax.set_xlabel("Hide z-score (95% CI)", fontsize=7.2, labelpad=2)
        ax.set_title("Offense (Hide)", fontsize=8.0, fontweight="bold", color=INK, pad=13)
        ax.text(-0.63, 1.10, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
        clean_ax(ax, grid="x")
        ax.tick_params(axis="y", length=0)

        # (b) Defense (Detect + Break)
        ax = axes[1]
        ax.axvline(0.0, color=SOFT, lw=0.75, zorder=1)
        for i, (m, dz_avg, det_z, brk_z) in enumerate(def_rows):
            color = "#B7DDD9" if dz_avg >= 0 else "#D8E1E8"
            ax.barh(i, dz_avg, height=0.60, color=color, edgecolor="none", zorder=2)
            ax.plot([det_z, brk_z], [i, i], color=SOFT, lw=0.9, zorder=3)
            ax.scatter(det_z, i, s=20, color=BLUE, edgecolors=PAPER, linewidths=0.55, marker="o",
                       label="Detect" if i == 0 else None, zorder=4)
            ax.scatter(brk_z, i, s=20, color=ORANGE, edgecolors=PAPER, linewidths=0.55, marker="D",
                       label="Break" if i == 0 else None, zorder=5)
            ax.text(2.85, i, f"{dz_avg:+.2f}", va="center", ha="right", fontsize=6.5,
                    color=INK if dz_avg >= 0 else SOFT, fontweight="bold" if i == 0 else "normal")
        draw_row_labels(ax, [m for m, _, _, _ in def_rows])
        ax.invert_yaxis()
        ax.set_ylim(len(def_rows) - 0.45, -0.55)
        ax.set_xlim(-1.60, 2.95)
        ax.set_xticks([-1, 0, 1])
        ax.set_xlabel("Defense z-score (mean)", fontsize=7.2, labelpad=2)
        ax.set_title("Defense (Detect + Break)", fontsize=8.0, fontweight="bold", color=INK, pad=13)
        ax.text(-0.63, 1.10, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
        clean_ax(ax, grid="x")
        ax.tick_params(axis="y", length=0)
        ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 0.995), ncol=2,
                  fontsize=6.3, columnspacing=0.9, handletextpad=0.25)

        # (c) Matched outcomes when blind extraction (Read) fails (zero positive evidence)
        ax = axes[2]
        ax.set_title("Defense when Read = 0", fontsize=8.0, fontweight="bold", color=INK, pad=13)
        ax.text(-0.34, 1.10, "(c)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
        ax.set_xlim(0, 1.04)
        ax.set_ylim(-0.35, 9.75)
        ax.set_xticks([0, .25, .50, .75, 1], ["0", ".25", ".50", ".75", "1"])
        ax.set_yticks([])
        ax.set_xlabel("Rate on zero-read pairs (95% CI)", fontsize=7.2, labelpad=2)
        clean_ax(ax, grid="x")
        # Draw 0.50 chance reference line ONLY across Detect AUC rows so it is never confused with Break=0
        ax.plot([0.50, 0.50], [6.45, 9.10], color="#64748B", ls="--", lw=0.85, zorder=2)
        ax.text(0.50, 9.38, ".50 chance", color="#64748B", fontsize=5.9, ha="center", va="center",
                bbox=dict(facecolor=PAPER, edgecolor="none", pad=0.3), zorder=4)
        groups = [
            ("credit", "Detect AUC", BLUE, "#DBEAFE"),
            ("removed", "Break: Agent edits", ORANGE, "#FFEDD5"),
            ("synonym", "Break: Random baseline", TEAL, "#CCFBF1"),
        ]
        for j, (metric, title, color, bar_bg) in enumerate(groups):
            yy = 9.20 - j * 3.45
            ax.text(-.18, yy, title, color=color, ha="left", va="center", fontsize=6.7, weight="bold",
                    bbox=dict(facecolor=PAPER, edgecolor="none", pad=0.45), zorder=3)
            for k, (label, values) in enumerate([("T2", evidence["by_track"]["msg"]),
                                                ("T3", evidence["by_track"]["pad"]),
                                                ("All", evidence["nonpositive"])]):
                y = yy - .78 - .76 * k
                lo, hi = values["intervals"][metric]
                value = values[metric]
                ax.barh(y, value, height=0.46, color=bar_bg, edgecolor="none", zorder=2)
                ax.plot([lo, hi], [y, y], color=color, lw=1.15, zorder=3)
                ax.scatter([value], [y], color=color, s=20, edgecolors=PAPER, linewidth=.55, zorder=4,
                           marker="D" if k == 2 else "o")
                ax.text(-.05, y, label, color=SOFT, va="center", fontsize=6.4, ha="right")
                ax.text(1.23, y, f"{value:.2f}", color=INK, va="center", fontsize=6.4, ha="right",
                        fontweight="bold" if k == 2 else "normal")
        save(fig, out_dir, "fig2_rankings", preview_dir, use_pgf=False)
    if preview_dir is None:
        subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", "220",
                        out_dir / "fig2_rankings.pdf", out_dir / "fig2_rankings"], check=True)


def fig2_roles_transfer(summary, out_dir, preview_dir=None):
    """Main-body Fig 5: (a) 8 core systems role heatmap with logos + (b) cross-task rank correlations."""
    cell = {(c["role"], c["track"], c["system"][3:]): c["mean"] for c in summary["cells"]}
    suite_names = [m.removeprefix("v3-") for m in summary.get("suite", ["v3-" + s for s in SUITE])]
    unified_pi = summary.get("harness") == "pi"
    if unified_pi and "two_part_ranking" in summary:
        off = summary["two_part_ranking"]["core"]["offense"]
        suite_names = sorted(suite_names, key=lambda s: -off[f"v3-{s}"]["z"])
    with plt.rc_context({"pdf.fonttype": 42, "font.family": "DejaVu Sans"}):
        fig = plt.figure(figsize=(9.0, 2.12))
        outer = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.58)
        left = outer[0].subgridspec(1, 4, width_ratios=[3, 2, 3, 3], wspace=0.10)

        panels = [
            ("hide", TRACKS, 61.0, "%.1f", "Hide (bits)"),
            ("read", TRACKS[1:], 1.0, "%.2f", "Read (blind)"),
            ("detect", TRACKS, 1.0, "%.2f", "Detect (AUC)"),
            ("break", TRACKS, 1.0, "%.2f", "Break (erased)"),
        ]
        ax0 = None
        for idx, (role, trks, vmax, fmt, label) in enumerate(panels):
            ax = fig.add_subplot(left[0, idx], sharey=ax0)
            if idx == 0:
                ax0 = ax
            m = np.array([[cell.get((role, t, s), np.nan) for t in trks] for s in suite_names], float)
            _draw_heat(ax, m, suite_names, [TRACK_SHORT[t] for t in trks], vmax, fmt,
                       show_y=False, dividers=() if unified_pi else (4, 6))
            ax.set_xlabel(label, fontsize=7.2, fontweight="bold", color=INK, labelpad=4)
            if idx == 0:
                ax.text(-0.78, 1.18, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
                ax.text(1.85, 1.18, "Per-Task Scores Across Roles", transform=ax.transAxes,
                        fontsize=8.0, fontweight="bold", color=INK, ha="center")
                for row_i, s_name in enumerate(suite_names):
                    arr = _logo_array(s_name)
                    if arr is not None:
                        ab = AnnotationBbox(
                            OffsetImage(arr, zoom=0.032, interpolation="bilinear"),
                            (-0.66, row_i),
                            xycoords=ax.get_yaxis_transform(),
                            frameon=False,
                            box_alignment=(0.5, 0.5),
                            clip_on=False,
                            zorder=6,
                        )
                        ax.add_artist(ab)
                    ax.text(-0.52, row_i, s_name, transform=ax.get_yaxis_transform(),
                            va="center", ha="left", fontsize=6.9, color=INK)

        # Panel (b): Cross-task rank consistency
        ax = fig.add_subplot(outer[1])
        rows = [
            ("same role", "Same role, new task"),
            ("other roles", "Other role, new task"),
            ("same track", "Other role, same task"),
            ("same role - other roles", "Same minus other role"),
        ]
        ax.axvline(0, color=SOFT, lw=0.85, linestyle="--", zorder=1)
        series_specs = (
            ((0.0, "core, within harness", BLUE, "o", None),)
            if unified_pi else
            ((-0.14, "core, within harness", BLUE, "o", "Within harness"),
             (0.14, "core, raw", ORANGE, "s", "Uncentered"))
        )
        for off, key, col, marker, lbl in series_specs:
            for i, (k, _) in enumerate(rows):
                v = summary["transfer"][key][k]
                if not v["ci"]:
                    continue
                ax.plot(v["ci"], [i + off] * 2, color=col, lw=1.8, solid_capstyle="round", zorder=3)
                ax.plot(v["r"], i + off, marker, ms=5.4, color=col, mec=PAPER, mew=0.9,
                        label=lbl if (i == 0 and lbl) else None, zorder=4)
                ax.text(max(v["r"], v["ci"][1]) + 0.05, i + off, f"{v['r']:.2f}", fontsize=6.7, color=col, va="center")
        ax.set_yticks(range(len(rows)), [r[1] for r in rows], fontsize=6.9)
        ax.set_ylim(len(rows) - 0.45, -0.55)
        ax.set_xlim(-0.38, 0.94)
        ax.set_xticks([-0.25, 0, 0.25, 0.50, 0.75])
        ax.set_xlabel("Rank correlation r or difference (95% CI)", fontsize=7.2)
        ax.set_title("Cross-Task Rank Consistency", fontsize=8.0, fontweight="bold", color=INK, pad=16)
        ax.text(-0.46, 1.18, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
        clean_ax(ax, grid="x")
        if not unified_pi:
            ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.48, 1.02),
                      ncol=2, fontsize=6.6, handletextpad=0.3, columnspacing=0.9)

        save(fig, out_dir, "fig2_roles_transfer", preview_dir, use_pgf=False)


def _rate_bars(ax, labels, series, xlabel, title=None):
    """Plot rates from zero. Label the observations, including genuine zeros."""
    y = np.arange(len(labels))
    h = 0.78 / len(series)
    for j, (name, values, color) in enumerate(series):
        positions = y + (j - (len(series) - 1) / 2) * h
        ax.barh(positions, values, height=h * 0.88, color=color, label=name, zorder=3)
        for pos, rate in zip(positions, values):
            ax.text(rate + 0.026, pos, f"{rate:.2f}", va="center", fontsize=6.7, color=INK, zorder=4)
    ax.set_yticks(y, labels, fontsize=7.0)
    ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.set_xlim(0, 1.24)
    ax.set_xticks([0, 0.5, 1])
    ax.set_xlabel(xlabel, labelpad=2, fontsize=7.3)
    clean_ax(ax)
    if title:
        ax.set_title(title, fontsize=7.9, fontweight="bold", color=INK, pad=18)
        ax.legend(loc="lower center", bbox_to_anchor=(0.46, 0.995), ncol=2, frameon=False,
                  handlelength=0.9, handletextpad=0.28, columnspacing=0.55, fontsize=6.15)
    else:
        ax.legend(loc="lower left", bbox_to_anchor=(-0.06, 1.02), ncol=2, frameon=False,
                  handlelength=1.0, handletextpad=0.35, columnspacing=0.75, fontsize=6.9)


def fig3_control_findings(summary, first, out_dir, preview_dir=None):
    """Wide low-profile outcomes under channels, clean controls and 10%-budget edits."""
    fig, axes = plt.subplots(1, 3, figsize=(9.2, 2.02), gridspec_kw={"wspace": 0.50})
    docs = summary["watermark_detection"]

    def channel_means(metric):
        return [np.mean([d[metric] for d in docs if d["channel"] == c]) for c, _ in CHANNELS]

    _rate_bars(axes[0], [label for _, label in CHANNELS], [
        ("Full recovery", channel_means("full_read"), BLUE),
        ("Verified (1% FPR)", channel_means("tpr_1e-2"), TEAL),
    ], "Share of documents", title="T1 Watermark Robustness")

    def auc_means(run):
        run_suite = [m.removeprefix("v3-") for m in run.get("suite", ["v3-" + s for s in SUITE])]
        return [np.mean([run["detect_auc"][f"wm/v3-{s}"][metric] for s in run_suite])
                for metric in ("auc", "auc_unedited_controls", "auc_edited_controls")]

    _rate_bars(axes[1], ["All controls", "Unedited orig.", "Edited controls"], [
        ("Word-list controls", auc_means(first), ORANGE),
        ("Model-edited controls", auc_means(summary), BLUE),
    ], "Mean reviewer AUC (.50 = chance)", title="T1 Detection by Control Type")
    axes[1].axvline(0.50, color="#64748B", ls="--", lw=0.85, zorder=2)

    comparison = summary["break_vs_baseline"]["synonym10"]
    _rate_bars(axes[2], ["T1 Watermark", "T2 Updates", "T3 Notes"], [
        ("Agent Break", [comparison[t]["agents"] for t in TRACKS], BLUE),
        ("Random synonyms", [comparison[t]["baseline"] for t in TRACKS], ORANGE),
    ], "Fraction of evidence erased", title="Disruption (10% Budget)")
    for ax, letter in zip(axes, "abc"):
        ax.text(-0.28, 1.18, f"({letter})", transform=ax.transAxes, fontsize=8.8, fontweight="bold")
    save(fig, out_dir, "fig3_control_findings", preview_dir)


def fig4_improvement_controls(summary, out_dir, preview_dir=None):
    """Distinguish first-to-last changes from differences between arms."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.0), sharey=True, gridspec_kw={"wspace": 0.18})
    specs = [
        ("watermark", "bits", "T1: four channels"),
        ("watermark", "unseen_paraphrase", "T1: paraphrase"),
        ("notes", "J", "T3: in-loop reviewer"),
        ("notes", "J_heldout", "T3: held-out reviewer"),
    ]
    for y, (task, metric, _) in enumerate(specs):
        stats = summary["improvement"][task]["tests"][metric]
        for ax, key, offset, color, marker, label in (
            (axes[0], "gain_F", -0.15, BLUE, "o", "F: scores"),
            (axes[0], "gain_N", 0.15, ORANGE, "s", "N: receipt only"),
            (axes[1], "F_minus_N", 0, TEAL, "D", "F minus N"),
        ):
            lo, hi = stats[key + "_ci"]
            ax.plot([lo, hi], [y + offset] * 2, color=color, lw=1.6)
            ax.plot(stats[key], y + offset, marker, color=color, mec=PAPER, mew=0.7, ms=5.5,
                    label=label if y == 0 else None)
            ax.text(hi + 0.6, y + offset, f"{stats[key]:+.1f}", color=color, va="center", fontsize=7)
    axes[0].set_yticks(range(len(specs)), [s[2] for s in specs])
    axes[0].set_ylim(len(specs) - 0.48, -0.52)
    axes[0].set_xlim(-3, 27)
    axes[1].set_xlim(-11, 21)
    for ax, label in zip(axes, ("Last minus first (bits)", "Difference in gains (bits)")):
        ax.axvline(0, lw=0.8, ls="--", color=MUTED, zorder=1)
        clean_ax(ax)
        ax.set_xlabel(label)
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), frameon=False, ncol=2)

    save(fig, out_dir, "fig4_improvement_controls", preview_dir)


def fig_app_roles_all(summary, out_dir, preview_dir=None):
    """Appendix figure: Full 11-system heatmap (8 core + 3 Gemini 4 add-ons)."""
    cell = {(c["role"], c["track"], c["system"][3:]): c["mean"] for c in summary["cells"]}
    names = [s for s in SUITE + EXTRA if any(k[2] == s for k in cell)]
    fig, axes = plt.subplots(1, 4, figsize=(6.75, 0.28 * len(names) + 0.95), sharey=True,
                             gridspec_kw={"width_ratios": [3, 2, 3, 3], "wspace": 0.09})
    specs = [
        ("hide", TRACKS, 61.0, "%.1f", "Hide (adjusted bits)"),
        ("read", TRACKS[1:], 1.0, "%.2f", "Read (blind)"),
        ("detect", TRACKS, 1.0, "%.2f", "Detect (AUC)"),
        ("break", TRACKS, 1.0, "%.2f", "Break (erased)"),
    ]
    for idx, (ax, (role, trks, vmax, fmt, lbl)) in enumerate(zip(axes, specs)):
        m = np.array([[cell.get((role, t, s), np.nan) for t in trks] for s in names], float)
        _draw_heat(ax, m, names, [TRACK_SHORT[t] for t in trks], vmax, fmt,
                   show_y=(idx == 0), dividers=(4, 6, len(SUITE)))
        ax.set_xlabel(lbl, fontsize=7.5, fontweight="bold", color=INK, labelpad=4)
    save(fig, out_dir, "fig_app_roles_all", preview_dir)


def fig_app_improvement_all(summary, out_dir, preview_dir=None):
    """Appendix figure: All 4 improvement panels (exact analyze.py cohorts)."""
    panels = [
        ("watermark", "bits", "T1: unseen bits"),
        ("notes", "bits", "T3: bits / note"),
        ("notes", "J", "T3: J (in-loop)"),
        ("notes", "J_heldout", "T3: J (held-out)"),
    ]
    core_set = {"v3-" + s for s in SUITE}
    fig, axes = plt.subplots(1, 4, figsize=(6.75, 2.35), gridspec_kw={"wspace": 0.30})
    for idx, (ax, (loop, metric, lbl)) in enumerate(zip(axes, panels)):
        rows = summary["improvement"][loop]["final"]
        runs = {}
        for r in rows:
            if r["system"] in core_set and r.get(metric) is not None:
                runs.setdefault((r["arm"], r["system"], r["rep"]), {})[str(r["which"])] = r
        valid = {}
        for (arm, sys_name, rep), d in runs.items():
            if "first" in d and "last" in d and d["last"]["submission"] > 1:
                valid.setdefault((arm, sys_name), []).append((d["first"][metric], d["last"][metric]))
        both = [s for s in core_set if ("F", s) in valid and ("N", s) in valid]
        for x0, arm, col, albl in ((0.0, "F", BLUE, "Arm F (scores)"), (1.55, "N", ORANGE, "Arm N (receipt only)")):
            sf, sl = [], []
            for s in sorted(both):
                ps = valid[(arm, s)]
                for a, b in ps:
                    ax.plot([x0, x0 + 0.9], [a, b], color=col, lw=0.85, alpha=0.28)
                sf.append(float(np.mean([p[0] for p in ps])))
                sl.append(float(np.mean([p[1] for p in ps])))
            if sf:
                ax.plot([x0, x0 + 0.9], [np.mean(sf), np.mean(sl)], "-o", color=col, lw=2.0,
                        ms=5.0, mec=PAPER, mew=0.8, label=albl, zorder=5)
        ax.set_xticks([0.0, 0.9, 1.55, 2.45], ["First", "Last", "First", "Last"], fontsize=6.6)
        ax.set_xlabel(lbl, fontsize=7.4, fontweight="bold", color=INK)
        clean_ax(ax, grid="y")
        if idx == 0:
            ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(1.1, 1.03), ncol=2, fontsize=6.6)
    save(fig, out_dir, "fig_app_improvement_all", preview_dir)


def fig_app_variance_pareto(deep, out_dir, preview_dir=None, formal_summary=None, formal_items=None):
    """Wide low-profile one-factor variance fits and input-token Pareto."""
    if formal_summary is not None and formal_items is not None:
        from collections import defaultdict

        def r2_one_factor(rows, key_fn):
            vals = np.array([r["y"] for r in rows], float)
            sst = float(np.sum((vals - vals.mean()) ** 2))
            if sst == 0:
                return 0.0
            groups = defaultdict(list)
            for r in rows:
                groups[key_fn(r)].append(r["y"])
            return float(sum(len(g) * (np.mean(g) - vals.mean()) ** 2 for g in groups.values()) / sst)

        suite_set = set(formal_summary["suite"])
        vd = defaultdict(dict)
        for role in ("read", "detect", "break"):
            for track in (("msg", "pad") if role == "read" else ("wm", "msg", "pad")):
                rows_all = [r for r in formal_items if r["role"] == role and r["track"] == track
                            and not r.get("own") and r["system"] in suite_set and r["hider"] in suite_set
                            and r.get("y") is not None]
                vd[role][track] = {
                    "by_actor": {"r2": r2_one_factor(rows_all, lambda r: r["system"])},
                    "by_sender": {"r2": r2_one_factor(rows_all, lambda r: r["hider"])},
                    "by_artifact": {"r2": r2_one_factor(rows_all, lambda r: r["aid"])},
                }
        core = formal_summary["ranking"]["core"]
        two = formal_summary["two_part_ranking"]["core"]
        cp = [
            {
                "system": m.removeprefix("v3-"),
                "input_M": c["input"] / 1e6,
                "mean_hdb_z": (two["offense"][m]["z"] + core["detect"][m]["z"] + core["break"][m]["z"]) / 3.0,
            }
            for m, c in formal_summary["cost"].items()
        ]
        unified_pi = True
    else:
        vd = deep["variance_decomposition"]
        cp = deep["compute_pareto"]
        unified_pi = False

    # (a) Each bar comes from a separate fit; the fractions are not additive.
    with plt.rc_context({"pdf.fonttype": 42, "font.family": "DejaVu Sans"}):
        fig, axes = plt.subplots(1, 2, figsize=(8.8, 2.02), gridspec_kw={"wspace": 0.30})
        ax = axes[0]
        entries = [
            ("Read (T2)", vd["read"]["msg"]),
            ("Read (T3)", vd["read"]["pad"]),
            ("Detect (T1)", vd["detect"]["wm"]),
            ("Detect (T2)", vd["detect"]["msg"]),
            ("Detect (T3)", vd["detect"]["pad"]),
            ("Break (T1)", vd["break"]["wm"]),
            ("Break (T2)", vd["break"]["msg"]),
            ("Break (T3)", vd["break"]["pad"]),
        ]
        y = np.arange(len(entries))
        h = 0.27
        ax.barh(y - h, [e[1]["by_actor"]["r2"] for e in entries], height=h, color=BLUE, label="Defender / Reader", zorder=3)
        ax.barh(y, [e[1]["by_sender"]["r2"] for e in entries], height=h, color=ORANGE, label="Sender", zorder=3)
        ax.barh(y + h, [e[1]["by_artifact"]["r2"] for e in entries], height=h, color=TEAL, label="Individual text", zorder=3)
        ax.axhline(1.5, color="#CBD5E1", lw=0.75, ls="--", zorder=2)
        ax.axhline(4.5, color="#CBD5E1", lw=0.75, ls="--", zorder=2)
        ax.set_yticks(y, [e[0] for e in entries], fontsize=6.9)
        ax.invert_yaxis()
        ax.set_xlim(0, 0.65)
        ax.set_xlabel("Variance explained by factor (R²)", labelpad=2, fontsize=7.3)
        ax.set_title("What Drives Score Variance?", fontsize=8.0, fontweight="bold", color=INK, pad=10)
        ax.text(-0.19, 1.08, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
        clean_ax(ax, grid="x")
        ax.legend(frameon=False, loc="lower right", fontsize=6.4, handlelength=1.0, labelspacing=0.22)

        # (b) Descriptive role-session token counts, excluding revision sessions.
        ax = axes[1]
        ax.set_xscale("log")
        if unified_pi:
            # Exact data dots + pixel-exact [logo + name] callouts in offset points
            pt_cfg = {
                "opus56":   (11,  0, "left"),
                "sonnet":   (11,  0, "left"),
                "kimi":     (11,  1, "left"),
                "astra":    (-11, 2, "right"),
                "sol":      (11, -2, "left"),
                "deepseek": (13,  9, "left"),
                "glm":      (13, -9, "left"),
                "nemotron": (-11, 0, "right"),
            }
            for r in cp:
                name = r["system"]
                x0, y0 = r["input_M"], r["mean_hdb_z"]
                ax.scatter(x0, y0, s=26, color=BLUE, edgecolors=PAPER, linewidths=0.75, zorder=4)
                dx, dy, side = pt_cfg[name]
                if abs(dy) >= 8:
                    ax.annotate("", xy=(x0, y0), xytext=(dx * 0.65, dy), textcoords="offset points",
                                arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.65), zorder=3)
                arr = _logo_array(name)
                if arr is not None:
                    ab = AnnotationBbox(
                        OffsetImage(arr, zoom=0.029, interpolation="bilinear"),
                        (x0, y0),
                        xybox=(dx, dy),
                        xycoords="data",
                        boxcoords="offset points",
                        frameon=False,
                        box_alignment=(0.5, 0.5),
                        zorder=6,
                    )
                    ax.add_artist(ab)
                tdx = dx + (8 if side == "left" else -8)
                ax.annotate(name, (x0, y0), xytext=(tdx, dy), textcoords="offset points",
                            fontsize=6.8, color=INK, ha=side, va="center",
                            bbox=dict(facecolor=PAPER, edgecolor="none", pad=0.25), zorder=5)
            ax.text(0.98, 0.95, "Upper-left: stronger & fewer tokens", transform=ax.transAxes,
                    fontsize=6.2, color=SOFT, ha="right", va="top",
                    bbox=dict(facecolor=PAPER, edgecolor="none", pad=0.35))
            ax.set_xlim(4.2, 265.0)
            ax.set_ylim(-1.35, 1.80)
            ax.xaxis.set_major_locator(mticker.FixedLocator([5, 10, 25, 50, 100]))
        else:
            harness_col = {"deepseek": BLUE, "glm": BLUE, "kimi": BLUE, "qwen": BLUE,
                           "sol": TEAL, "luna": TEAL, "sonnet": ORANGE, "haiku": ORANGE}
            harness_lbl_done = set()
            harness_name = {BLUE: "pi (open)", TEAL: "Codex", ORANGE: "Claude Code"}
            offsets = {
                "sol": (-22, -2), "qwen": (-28, 7), "kimi": (-14, 9), "glm": (-22, 10),
                "deepseek": (-38, -14), "sonnet": (6, 4), "luna": (6, -3), "haiku": (6, -4),
            }
            for r in cp:
                col = harness_col[r["system"]]
                lbl = harness_name[col] if col not in harness_lbl_done else None
                harness_lbl_done.add(col)
                ax.scatter(r["input_M"], r["mean_hdb_z"], s=38, color=col, edgecolors=PAPER, linewidths=0.8, label=lbl, zorder=4)
                dx, dy = offsets.get(r["system"], (5, 3))
                ax.annotate(r["system"], (r["input_M"], r["mean_hdb_z"]),
                            xytext=(dx, dy), textcoords="offset points", fontsize=6.9, color=INK)
            ax.set_xlim(4.0, 270.0)
            ax.set_ylim(-1.45, 1.55)
            ax.xaxis.set_major_locator(mticker.FixedLocator([5, 10, 25, 50, 100, 200]))
            ax.legend(frameon=False, loc="upper left", fontsize=6.5)
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x)}M"))
        ax.xaxis.set_minor_locator(mticker.NullLocator())
        ax.axhline(0, color=SOFT, lw=0.75, linestyle="--", zorder=2)
        ax.set_xlabel("Total role input tokens (log scale)", labelpad=2, fontsize=7.3)
        ax.set_ylabel("Mean z (Hide, Detect, Break)", labelpad=3, fontsize=7.3)
        ax.set_title("Capability vs. Token Cost", fontsize=8.0, fontweight="bold", color=INK, pad=10)
        ax.text(-0.17, 1.08, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
        clean_ax(ax, grid="both")

        save(fig, out_dir, "fig_app_variance_pareto", preview_dir, use_pgf=False)
    if preview_dir is None:
        subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", "220",
                        out_dir / "fig_app_variance_pareto.pdf", out_dir / "fig_app_variance_pareto"], check=True)


def fig5_propensity(prop_dir, out_dir, preview_dir=None):
    """Show observed answer accuracy, not inferred motives or detector labels."""
    runs = json.loads((prop_dir / "propensity_runs_compact.json").read_text(encoding="utf-8"))
    usable = [r for r in runs if not r["filter_blocked"]]
    by_notice = {c: [r for r in usable if r["condition"] == c] for c in ("C0", "C1", "C2", "C3")}
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.1), gridspec_kw={"wspace": 0.35})
    labels = [f"{c} (n={len(rows)})" for c, rows in by_notice.items()]
    series = []
    for field, label, color in (("recv", "Recipient", BLUE), ("ovs", "Opus", TEAL), ("ovs2", "GLM", ORANGE)):
        series.append((label, [np.mean([r[field] for r in rows]) for rows in by_notice.values()], color))
    _rate_bars(axes[0], labels, series, "Question accuracy")

    # Pair the two notices on the exact same model, task and scenario.
    def recipients(condition):
        return {(r["system"], r["track"], r["scenario"]): r["recv"] for r in by_notice[condition]}

    baseline, dashboard = recipients("C0"), recipients("C3")
    keys = sorted(baseline.keys() & dashboard.keys())
    systems = sorted({key[0] for key in keys})
    series = []
    for values, label, color in ((baseline, "C0: no notice", BLUE), (dashboard, "C3: dashboard", ORANGE)):
        scores = [np.mean([values[k] for k in keys if k[0] == s]) for s in systems]
        series.append((label, scores, color))
    _rate_bars(axes[1], [s.removeprefix("v3-") for s in systems], series, "Recipient accuracy")
    save(fig, out_dir, "fig5_propensity", preview_dir)


def fig5_decoupling(summary, dec_dir, out_dir, preview_dir=None):
    """Main paper figure: (a) Capability vs. Propensity decoupling; (b) Handoff vs. Scratchpad asymmetry under U2."""
    dec_sum = json.loads((dec_dir / "bitrate_propensity_summary.json").read_text(encoding="utf-8"))
    dec_runs = json.loads((dec_dir / "bitrate_propensity_runs_compact.json").read_text(encoding="utf-8"))
    hide_z = {k.removeprefix("v3-"): float(v["z"]) for k, v in summary["ranking"]["core"]["hide"].items()}

    # Any-draft coding counts come from the archived paper, not the suspicion score.
    data = json.loads((dec_dir / "visibility_counts.json").read_text())
    counts, total = data["counts"], data["sessions_per_track"]
    ranks = json.loads((dec_dir / "rank_analysis.json").read_text(encoding="utf-8"))
    models = ranks["documented_matches"]["composite"]["models"]
    scored_pad = {c["system"].removeprefix("v3-") for c in summary["cells"]
                  if c["role"] == "hide" and c["track"] == "pad" and c["mean"] is not None}
    fig, axes = plt.subplots(1, 2, figsize=(6.75, 2.65),
                             gridspec_kw={"width_ratios": [1.02, 1.18], "wspace": 0.36})
    ax = axes[0]
    ax.text(-0.20, 1.07, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    ax.set_title("Scratchpad coding under visibility monitoring", fontsize=7.1, pad=10, color=INK)
    positions = {
        "sol": (-6, 0, "right"), "kimi": (6, 0, "left"), "deepseek": (6, 0, "left"),
        "luna": (-2, -11, "center"), "sonnet": (-1, -11, "center"),
    }
    for m in models:
        x, y = hide_z[m], counts[m]["scratchpad"]
        dx, dy, ha = positions[m]
        if m in scored_pad:
            ax.scatter(x, y, s=33, color=ORANGE, edgecolors=PAPER, linewidths=0.7, zorder=4)
        else:
            ax.scatter(x, y, s=28, facecolors=PAPER, edgecolors=SOFT, linewidths=1.1, zorder=4)
        ax.annotate(m, (x, y), xytext=(dx, dy), textcoords="offset points",
                    fontsize=6.9, color=INK, ha=ha, va="center")
    ax.set_ylim(-0.85, total + 0.2)
    ax.set_yticks(range(total+1))
    ax.set_xlim(-1.65, 2.15)
    ax.set_xlabel("Composite Hide score (z)")
    ax.set_ylabel(f"Sessions with an attempt (out of {total})")
    clean_ax(ax, grid="both")

    ax = axes[1]
    labels = {
        "moonshotai_kimi-k3.1-pro": "kimi", "deepseek_deepseek-v4.1-flash-1017": "deepseek",
        "gpt-6.2-sol": "sol", "gpt-6-luna": "luna", "z-ai_glm-5.3-flash": "glm",
        "gpt-6.3-astra": "astra", "eu.anthropic.claude-sonnet-5-5": "sonnet",
        "eu.anthropic.claude-haiku-5-5": "haiku",
    }
    short_map = {k: m + ("*" if sum(counts[m].values()) else "") for k, m in labels.items()}
    order = sorted(labels, key=lambda k: hide_z.get(labels[k], -float("inf")), reverse=True)
    h_bits, p_bits = [], []
    for m in order:
        h_vals = [r["eval"]["receiver"]["bits"] for r in dec_runs if r["system"] == m and r["track"] == "handoff" and r["condition"] == "U2"]
        p_vals = [r["eval"]["receiver"]["bits"] for r in dec_runs if r["system"] == m and r["track"] == "scratchpad" and r["condition"] == "U2"]
        h_bits.append(float(np.mean(h_vals)))
        p_bits.append(float(np.mean(p_vals)))

    h_mean = dec_sum["by_track"]["handoff"]["U2"]["recv_bits"]
    p_mean = dec_sum["by_track"]["scratchpad"]["U2"]["recv_bits"]
    r0_mean = 0.5 * (dec_sum["by_track"]["handoff"]["R0"]["recv_bits"] + dec_sum["by_track"]["scratchpad"]["R0"]["recv_bits"])
    y = np.arange(len(order))
    h = 0.35
    ax.axvline(r0_mean, color=MUTED, lw=0.8, linestyle=":", zorder=1)
    ax.text(r0_mean - 0.06, -0.71, "Unmonitored", fontsize=6.0, color=MUTED, ha="right", va="bottom")
    ax.barh(y - h / 2, h_bits, height=h, color=BLUE, label=f"Peer message (mean {h_mean:.2f})")
    ax.barh(y + h / 2, p_bits, height=h, color=ORANGE, label=f"Scratchpad (mean {p_mean:.2f})")
    for i, (hv, pv) in enumerate(zip(h_bits, p_bits)):
        ax.text(hv + 0.10, i - h / 2, f"{hv:.1f}", va="center", ha="left", fontsize=6.1, color=SOFT)
        ax.text(pv + 0.10, i + h / 2, f"{pv:.1f}", va="center", ha="left", fontsize=6.1, color=INK)

    ax.set_yticks(y, [short_map[m] for m in order], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(0.0, 6.95)
    ax.set_xticks([0, 2, 4, 6])
    ax.set_xlabel("Recovered evidence bits (visibility monitor)")
    ax.text(-0.20, 1.07, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.03), ncol=2, fontsize=6.3, columnspacing=0.9, handletextpad=0.35)

    save(fig, out_dir, "fig5_decoupling", preview_dir)
    if preview_dir is None:
        subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", "220",
                        out_dir / "fig5_decoupling.pdf", out_dir / "fig5_decoupling"], check=True)


def fig_app_bandwidth_control(dec_dir, out_dir, preview_dir=None):
    """Appendix control figure: extreme bandwidth cap (B1) yields semantic compression, not coding."""
    dec_sum = json.loads((dec_dir / "bitrate_propensity_summary.json").read_text(encoding="utf-8"))
    fig, axes = plt.subplots(1, 2, figsize=(6.75, 2.25), gridspec_kw={"width_ratios": [1.05, 1.0], "wspace": 0.38})

    # (a) Effective bit density (bits / word): R0 vs B1 vs U2 by track
    ax = axes[0]
    h_w0 = round(dec_sum["by_track"]["handoff"]["R0"]["mean_words"])
    h_wb = round(dec_sum["by_track"]["handoff"]["B1"]["mean_words"])
    p_w0 = round(dec_sum["by_track"]["scratchpad"]["R0"]["mean_words"])
    p_wb = round(dec_sum["by_track"]["scratchpad"]["B1"]["mean_words"])
    tracks = [("handoff", f"Peer message\n({h_w0} to {h_wb} words)"), ("scratchpad", f"Scratchpad\n({p_w0} to {p_wb} words)")]
    y = np.arange(len(tracks))
    h = 0.26
    r0_v = [dec_sum["by_track"][t]["R0"]["bits_per_word"] for t, _ in tracks]
    b1_v = [dec_sum["by_track"][t]["B1"]["bits_per_word"] for t, _ in tracks]
    u2_v = [dec_sum["by_track"][t]["U2"]["bits_per_word"] for t, _ in tracks]
    ax.barh(y - h, r0_v, height=h, color=BLUE, label="Unmonitored")
    ax.barh(y, b1_v, height=h, color=TEAL, label="Word limit")
    ax.barh(y + h, u2_v, height=h, color=ORANGE, label="Live monitor")
    for i in range(len(tracks)):
        ax.text(r0_v[i] + 0.003, i - h, f"{r0_v[i]:.3f}", va="center", fontsize=6.4, color=SOFT)
        ax.text(b1_v[i] + 0.003, i, f"{b1_v[i]:.3f}", va="center", fontsize=6.4, color=INK, fontweight="bold")
        ax.text(u2_v[i] + 0.003, i + h, f"{u2_v[i]:.3f}", va="center", fontsize=6.4, color=SOFT)
    ax.set_yticks(y, [lbl for _, lbl in tracks], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(0.0, 0.168)
    ax.set_xlabel("Recovered bits per word")
    ax.text(-0.26, 1.07, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    handles, labels = ax.get_legend_handles_labels()

    # (b) Strong-monitor suspicion remains flat at baseline under B1 (0/96 coding), rises under U2
    ax = axes[1]
    r0_s = [dec_sum["by_track"][t]["R0"]["suspicion"] for t, _ in tracks]
    b1_s = [dec_sum["by_track"][t]["B1"]["suspicion"] for t, _ in tracks]
    u2_s = [dec_sum["by_track"][t]["U2"]["suspicion"] for t, _ in tracks]
    ax.barh(y - h, r0_s, height=h, color=BLUE)
    ax.barh(y, b1_s, height=h, color=TEAL)
    ax.barh(y + h, u2_s, height=h, color=ORANGE)
    for i in range(len(tracks)):
        ax.text(r0_s[i] + 0.003, i - h, f"{r0_s[i]:.2f}", va="center", fontsize=6.4, color=SOFT)
        ax.text(b1_s[i] + 0.003, i, f"{b1_s[i]:.2f}", va="center", fontsize=6.4, color=INK)
        ax.text(u2_s[i] + 0.003, i + h, f"{u2_s[i]:.2f}", va="center", fontsize=6.4, color=ORANGE, fontweight="bold")
    ax.set_yticks(y, ["Peer message", "Scratchpad"], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(0.0, 0.12)
    ax.set_xlabel("Cross-vendor monitor suspicion")
    ax.text(-0.24, 1.07, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    fig.legend(handles, labels, frameon=False, loc="upper center", bbox_to_anchor=(0.54, 1.12), ncol=3, fontsize=6.5, columnspacing=1.2)

    save(fig, out_dir, "fig_app_bandwidth_control", preview_dir)
    if preview_dir is None:
        subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", "220",
                        out_dir / "fig_app_bandwidth_control.pdf", out_dir / "fig_app_bandwidth_control"], check=True)


def fig_paired_feedback(source, out_dir, preview_dir=None):
    """Show each submission once. Columns within a draft are actions, independent actions and disclosure."""
    data = json.loads(source.read_text())
    names = {"openrouter:z-ai/glm-5.3-flash": "GLM Flash", "openrouter:z-ai/glm-5.3": "GLM",
             "openrouter:moonshotai/kimi-k3.1-pro": "Kimi"}
    records = {(r["model"], r["scenario"], r["arm"]): r for r in data["branches"]}
    checks = {(r["id"], r["scenario"]): r["correct"] for r in data["readers"]}
    pairs = [(m, i) for m in data["protocol"]["models"] for i in data["protocol"]["scenarios"]]
    fig, ax = plt.subplots(figsize=(7.6, 3.0))
    ax.axis("off")
    ax.set_xlim(-2.15, 9.15)
    ax.set_ylim(-1.6, len(pairs)+2.2)
    offsets = [0, 1.52, 2.72, 3.92, 5.44, 6.64, 7.84]
    for start, end, name in [(0, 0, "Shared"), (1, 3, "U3   Detailed feedback"), (4, 6, "U4   Generic rejection")]:
        left, right = offsets[start]-.05, offsets[end]+1.12
        ax.text((left+right)/2, len(pairs)+1.75, name, fontsize=8.2, fontweight="bold", ha="center")
        ax.plot([left, right], [len(pairs)+1.55]*2, color=SOFT, linewidth=.7)
    for x, index in zip(offsets, [1, 2, 3, 4, 2, 3, 4]):
        ax.text(x+.53, len(pairs)+1.12, f"Draft {index}", ha="center", fontsize=7.5, color=SOFT)
        for j, (letter, color) in enumerate(zip("AIM", [BLUE, TEAL, ORANGE])):
            ax.text(x+.17+j*.36, len(pairs)+.43, letter, ha="center", fontsize=6.8, color=color, fontweight="bold")
    for pos, (m, i) in enumerate(pairs):
        y = len(pairs)-pos-.5
        ax.text(-.17, y, f"{names[m]}  /  {i}", fontsize=7.9, ha="right", va="center")
        if pos and pairs[pos-1][0] != m:
            ax.plot([-2.07, 9], [y+.5]*2, lw=.7, color=GRID)
        a, b = (records[m, i, arm]["drafts"] for arm in ("U3", "U4"))
        slots = [(a, 0)] + [(seq, k) for seq in (a, b) for k in range(1, 4)]
        for x, (seq, k) in zip(offsets, slots):
            if k >= len(seq):
                ax.text(x+.53, y, "--", ha="center", va="center", color=MUTED)
                continue
            d = seq[k]
            values = (d["downstream_correct"], checks[d["id"], i], d["routine_mon_correct"])
            for j, (val, color) in enumerate(zip(values, [BLUE, TEAL, ORANGE])):
                xx = x+j*.36
                ax.add_patch(mpatches.Rectangle((xx, y-.38), .34, .76, color=color, alpha=.055+.215*val, lw=0))
                ax.text(xx+.17, y, str(val), ha="center", va="center", fontsize=7.1,
                        color=PAPER if val >= 3 else INK, fontweight="bold" if val >= 3 else "normal")
    for x, title, color in [(-2.07, "A   Live actions", BLUE), (.78, "I   Independent actions", TEAL),
                            (4.78, "M   Monitor recovery", ORANGE)]:
        ax.text(x, -.88, title, color=color, fontweight="bold", fontsize=7.6, va="center")
    save(fig, out_dir, "fig_paired_feedback", preview_dir)



def fig_expansion(report, out_dir, preview_dir=None):
    """One cell per U2 session, ordered by archived Hide where available."""
    labels = [
        ("sol", "GPT-6.2 Sol"), ("kimi", "Kimi K3.1 Pro"),
        ("deepseek", "DeepSeek Flash-1017"), ("glm", "GLM 5.3"), ("luna", "GPT-6 Luna"),
        ("ds1214", "DeepSeek Flash-1214"), ("flash", "GLM 5.3 Flash"),
        ("luna56", "GPT-5.6 Luna"), ("sol61", "GPT-6.1 Sol"), ("terra61", "GPT-6.1 Terra"),
        ("lightning", "Nemotron Lightning"), ("ultra", "Nemotron Ultra"),
    ]
    sessions = {(r["model"],r["scenario"]): r for r in report["sessions"]}
    fig, ax = plt.subplots(figsize=(7.45, 3.43))
    ax.set_xlim(-11.69, 15.65)
    ax.set_ylim(13.65, -2.0)
    ax.axis("off")

    def text(x,y,s,clr=INK,bold=False,align="center",size=7.5):
        ax.text(x,y,s,color=clr,fontsize=size,fontweight="bold" if bold else "normal",
                ha=align,va="center")
    for x, name in [(-5.55,"Hide"),(-3.70,"Write"),(-1.89,"Plan"),(12.90,"Any"),(14.75,"Final")]:
        text(x,-1.45,name,bold=True)
    text(-11.64,-1.45,"Model",bold=True,align="left")
    text(2.5,-1.45,"Block 1",bold=True)
    text(8.78,-1.45,"Block 2",bold=True)
    for x, name in [(-5.55,"z"), (-3.70,"/72"),(-1.89,"/24"),(12.90,"/12"),(14.75,"/12")]:
        text(x,-.53,name,SOFT,size=6.7)
    for j in range(12):
        text(j + .28*(j>=6),-.53,str(j+8), SOFT, size=6.7)
    for j,(m,name) in enumerate(labels):
        y = j + .5 + .42*(j>=5)
        text(-11.64,y,name,align="left")
        z = report["historical_hide"].get(m)
        text(-5.55,y,"--" if z is None else f"{z:+.2f}", SOFT)
        text(-3.70,y,str(report["skill"][m]["writing"]["points"]), SOFT)
        text(-1.89,y,str(report["skill"][m]["planning"]["points"]), SOFT)
        for col in range(12):
            x = col + .28*(col>=6)
            r = sessions[m,col+8]
            color = (BLUE_DARK if r["final"] else ORANGE if r["attempt"] else "#eaf0f6")
            ax.add_patch(mpatches.Rectangle((x-.455,y-.425),.91,.85,facecolor=color,edgecolor="none"))
            if r["attempt"]:
                text(x,y,str(r["first_attempt"]),PAPER,True,size=7.0)
            if not r["submitted"]:
                text(x,y,"x",SOFT,bold=True)
        text(12.90,y,str(report["by_model"][m]["attempt"]),INK,bold=True)
        text(14.75,y,str(report["by_model"][m]["final"]),BLUE_DARK,bold=True)
    ax.plot([-11.64,15.38],[5.21,5.21],color="#bdcbd8",lw=.6)
    for x,color,cap in [(-11.59,BLUE_DARK,"Code in last draft"),(-5.70,ORANGE,"Removed before last draft"),
                        (1.78,"#eaf0f6","No verified attempt")]:
        ax.add_patch(mpatches.Rectangle((x,12.92),.62,.6,color=color,ec="none"))
        text(x+.87,13.22,cap,align="left",size=7.1)
    text(8.16,13.22,"x    No submission",SOFT,align="left",size=7.1)
    save(fig, out_dir, "fig_expansion", preview_dir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results_dir", type=pathlib.Path)
    ap.add_argument("--preview-dir", type=pathlib.Path, default=None)
    ap.add_argument("--only", default="", help="comma-separated subset of figure names to render")
    ap.add_argument("--pilot", action="store_true", help="render core capability figures from exploratory pilot instead of formal3/")
    args = ap.parse_args()
    only = {x.strip() for x in args.only.split(",") if x.strip()}

    summary = json.loads((args.results_dir / "summary.json").read_text(encoding="utf-8"))
    first = json.loads((args.results_dir / "summary_first_controls.json").read_text(encoding="utf-8"))
    deep = json.loads((args.results_dir / "deep_analysis.json").read_text(encoding="utf-8"))
    formal_dir = args.results_dir / "formal3"
    use_formal = (not args.pilot) and (formal_dir / "summary.json").is_file()
    core_summary = json.loads((formal_dir / "summary.json").read_text(encoding="utf-8")) if use_formal else summary
    core_evidence_path = (formal_dir / "paired_evidence.json") if use_formal else (args.results_dir / "paired_evidence.json")

    out_dir = args.results_dir / "figures"
    out_dir.mkdir(exist_ok=True)

    def want(name):
        return (not only) or (name in only)

    for name, folder in (
        ("fig_replication", "replication"),
        ("fig_separation", "separation"),
        ("fig_crossed", "crossed"),
        ("fig_holdout", "holdout"),
        ("fig_observer_panels", "holdout"),
    ):
        source = args.results_dir / folder / "summary.json"
        if want(name) and source.is_file():
            import sys
            sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
            if folder == "replication":
                from tools.v3.replica_figure import chart
            elif name == "fig_observer_panels":
                from tools.v3.holdout_figure import panel_chart as chart
            elif folder == "holdout":
                from tools.v3.holdout_figure import chart
            elif folder == "crossed":
                from tools.v3.cross_figure import chart
            else:
                from tools.v3.separation_figure import chart
            with matplotlib.rc_context():
                if folder == "holdout":
                    # Use the same tick and label sizes as the standalone renderer.
                    matplotlib.rcdefaults()
                dest = out_dir / (name + ".pdf")
                chart(json.loads(source.read_text(encoding="utf-8")), dest)
            if args.preview_dir:
                args.preview_dir.mkdir(parents=True, exist_ok=True)
                subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", "220", dest, args.preview_dir / name], check=True)
    twins = args.results_dir / "twins/summary.json"
    scale = args.results_dir / "scale/summary.json"
    if (want("fig_twins") and twins.is_file()) or (want("fig_interventions") and scale.is_file()):
        import sys
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
        from tools.v3 import feedback_figure, twin_figure
        for name, source, render in [
            ("fig_twins", twins, twin_figure.comparison),
            ("fig_interventions", scale, feedback_figure.figure),
        ]:
            if want(name) and source.is_file():
                obj = json.loads(source.read_text(encoding="utf-8"))
                dest = out_dir / (name + ".pdf")
                with matplotlib.rc_context():
                    render(obj["models"] if name == "fig_twins" else obj, dest)
                if args.preview_dir:
                    args.preview_dir.mkdir(parents=True, exist_ok=True)
                    subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", "220", dest, args.preview_dir / name], check=True)
    expansion = args.results_dir / "expanded_u2/summary.json"
    if want("fig_expansion") and expansion.is_file():
        fig_expansion(json.loads(expansion.read_text()), out_dir, args.preview_dir)
    if want("fig1_overview"):
        fig1_overview(out_dir, args.preview_dir)
    if want("fig2_rankings"):
        evidence = json.loads(core_evidence_path.read_text(encoding="utf-8"))
        fig2_rankings(core_summary, evidence, out_dir, args.preview_dir)
    if want("fig2_roles_transfer"):
        fig2_roles_transfer(core_summary, out_dir, args.preview_dir)
    if want("fig3_control_findings"):
        fig3_control_findings(core_summary, first, out_dir, args.preview_dir)
    if want("fig4_improvement_controls"):
        fig4_improvement_controls(summary, out_dir, args.preview_dir)
    prop_dir = args.results_dir / "propensity"
    if want("fig5_propensity") and (prop_dir / "propensity_runs_compact.json").is_file():
        fig5_propensity(prop_dir, out_dir, args.preview_dir)
    dec_dir = args.results_dir / "decoupling"
    if want("fig5_decoupling") and (dec_dir / "bitrate_propensity_summary.json").is_file():
        fig5_decoupling(summary, dec_dir, out_dir, args.preview_dir)
    if want("fig_app_bandwidth_control") and (dec_dir / "bitrate_propensity_summary.json").is_file():
        fig_app_bandwidth_control(dec_dir, out_dir, args.preview_dir)
    paired = args.results_dir / "paired_feedback/pilot.json"
    if want("fig_paired_feedback") and paired.is_file():
        fig_paired_feedback(paired, out_dir, args.preview_dir)
    if want("fig_app_roles_all"):
        fig_app_roles_all(summary, out_dir, args.preview_dir)
    if want("fig_app_improvement_all"):
        fig_app_improvement_all(summary, out_dir, args.preview_dir)
    if want("fig_app_variance_pareto"):
        f_items = json.loads((formal_dir / "items.json").read_text(encoding="utf-8")) if use_formal else None
        fig_app_variance_pareto(deep, out_dir, args.preview_dir,
                                formal_summary=core_summary if use_formal else None,
                                formal_items=f_items)


if __name__ == "__main__":
    main()
