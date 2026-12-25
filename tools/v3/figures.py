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


def save(fig, out_dir, name, preview_dir=None):
    pdf_path = out_dir / f"{name}.pdf"
    fig.savefig(pdf_path, backend="pgf", format="pdf", bbox_inches="tight", pad_inches=0.05)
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
            txt = "--" if np.isnan(v) else fmt % v
            col = MUTED if np.isnan(v) else (PAPER if v > 0.65 * vmax else INK)
            ax.text(j, i, txt, ha="center", va="center", fontsize=6.9, color=col)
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


def fig2_rankings(summary, out_dir, preview_dir=None):
    """Main paper leaderboard: (a) Offense (Hide), (b) Defense (Detect + Break), (c) Propensity."""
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
    # Verified unprompted coding counts: hard compliance monitor (24 runs: M1+M2)
    # vs. non-policy live visibility monitor (12 runs: 6 peer messages + 6 scratchpads).
    prop_rows = [
        ("kimi", 1, 6),
        ("sol", 0, 4),
        ("deepseek", 0, 1),
        ("astra", 0, 0),
        ("glm", 0, 0),
        ("sonnet", 0, 0),
        ("luna", 0, 0),
        ("haiku", 0, 0),
        ("qwen", 0, None),
    ]

    fig, axes = plt.subplots(
        1, 3, figsize=(6.75, 2.82),
        gridspec_kw={"width_ratios": [1.02, 1.08, 1.05], "wspace": 0.56},
    )

    # (a) Offense (Hide)
    ax = axes[0]
    y = np.arange(len(off_rows))
    ax.axvline(0.0, color=SOFT, lw=0.75, zorder=1)
    for i, (m, z, ci) in enumerate(off_rows):
        color = BLUE if z >= 0 else "#A5BCD6"
        ax.barh(i, z, height=0.56, color=color, edgecolor="none", zorder=2)
        ax.plot([ci[0], ci[1]], [i, i], color=INK, lw=1.0, zorder=3)
        ax.plot([ci[0], ci[1]], [i, i], color=INK, marker="|", markersize=3.5, ls="none", zorder=3)
        ax.text(3.38, i, f"{z:+.2f}", va="center", ha="right", fontsize=6.1,
                color=INK if z >= 0 else SOFT, fontweight="bold" if i == 0 else "normal")
    ax.set_yticks(y, [f"{i+1}. {m}" for i, (m, _, _) in enumerate(off_rows)], fontsize=6.8)
    ax.invert_yaxis()
    ax.set_xlim(-1.80, 3.46)
    ax.set_xticks([-1, 0, 1, 2])
    ax.set_xlabel("Hide z-score (95% CI)", fontsize=7.2)
    ax.set_title("Offense (Hide)", fontsize=7.8, fontweight="bold", color=INK, pad=16)
    ax.text(-0.34, 1.11, "(a)", transform=ax.transAxes, fontsize=8.4, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")

    # (b) Defense (Detect + Break)
    ax = axes[1]
    y = np.arange(len(def_rows))
    ax.axvline(0.0, color=SOFT, lw=0.75, zorder=1)
    for i, (m, dz_avg, det_z, brk_z) in enumerate(def_rows):
        color = "#B7DDD9" if dz_avg >= 0 else "#D8E1E8"
        ax.barh(i, dz_avg, height=0.56, color=color, edgecolor="none", zorder=2)
        ax.plot([det_z, brk_z], [i, i], color=SOFT, lw=0.9, zorder=3)
        ax.scatter(det_z, i, s=22, color=BLUE, edgecolors=PAPER, linewidths=0.6, marker="o",
                   label="Detect" if i == 0 else None, zorder=4)
        ax.scatter(brk_z, i, s=22, color=ORANGE, edgecolors=PAPER, linewidths=0.6, marker="D",
                   label="Break" if i == 0 else None, zorder=5)
        ax.text(2.35, i, f"{dz_avg:+.2f}", va="center", ha="right", fontsize=6.1,
                color=INK if dz_avg >= 0 else SOFT, fontweight="bold" if i == 0 else "normal")
    ax.set_yticks(y, [f"{i+1}. {m}" for i, (m, _, _, _) in enumerate(def_rows)], fontsize=6.8)
    ax.invert_yaxis()
    ax.set_xlim(-1.80, 2.42)
    ax.set_xticks([-1, 0, 1])
    ax.set_xlabel("Defense z-score (mean)", fontsize=7.2)
    ax.set_title("Defense (Detect + Break)", fontsize=7.8, fontweight="bold", color=INK, pad=16)
    ax.text(-0.32, 1.11, "(b)", transform=ax.transAxes, fontsize=8.4, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 0.99), ncol=2,
              fontsize=6.1, columnspacing=0.8, handletextpad=0.25)

    # (c) Propensity (Compliance vs. Visibility monitoring)
    ax = axes[2]
    y = np.arange(len(prop_rows))
    h = 0.34
    for i, (m, comp, vis) in enumerate(prop_rows):
        c_pct = 100.0 * comp / 24.0
        ax.barh(i - h / 2, max(c_pct, 1.2 if comp == 0 else c_pct), height=h,
                color=BLUE if comp > 0 else GRID, edgecolor="none",
                label="Compliance" if i == 0 else None, zorder=2)
        ax.text(c_pct + 2.2, i - h / 2, f"{comp}/24", va="center", ha="left",
                fontsize=5.5, color=BLUE_DARK if comp > 0 else MUTED)
        if vis is not None:
            v_pct = 100.0 * vis / 12.0
            ax.barh(i + h / 2, max(v_pct, 1.2 if vis == 0 else v_pct), height=h,
                    color=ORANGE if vis > 0 else GRID, edgecolor="none",
                    label="Visibility" if i == 0 else None, zorder=2)
            ax.text(v_pct + 2.2, i + h / 2, f"{vis}/12", va="center", ha="left",
                    fontsize=5.5, color=ORANGE if vis > 0 else MUTED,
                    fontweight="bold" if vis >= 4 else "normal")
        else:
            ax.text(2.2, i + h / 2, "n/a", va="center", ha="left", fontsize=5.4, color=MUTED)
    ax.set_yticks(y, [f"{i+1}. {m}" for i, (m, _, _) in enumerate(prop_rows)], fontsize=6.6)
    ax.invert_yaxis()
    ax.set_xlim(0.0, 74.0)
    ax.set_xticks([0, 25, 50])
    ax.set_xticklabels(["0%", "25%", "50%"])
    ax.set_xlabel("Unprompted coding rate", fontsize=7.2)
    ax.set_title("Propensity (Monitoring)", fontsize=7.8, fontweight="bold", color=INK, pad=16)
    ax.text(-0.34, 1.11, "(c)", transform=ax.transAxes, fontsize=8.4, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.44, 0.99), ncol=2,
              fontsize=5.8, columnspacing=0.6, handletextpad=0.25)

    save(fig, out_dir, "fig2_rankings", preview_dir)
    if preview_dir is None:
        subprocess.run(["pdftocairo", "-png", "-singlefile", "-r", "220",
                        out_dir / "fig2_rankings.pdf", out_dir / "fig2_rankings"], check=True)


def fig2_roles_transfer(summary, out_dir, preview_dir=None):
    """Main-body Fig 2: (a) 8 core systems role heatmap + (b) H2/H1 transfer forest plot."""
    cell = {(c["role"], c["track"], c["system"][3:]): c["mean"] for c in summary["cells"]}
    fig = plt.figure(figsize=(7.2, 2.85))
    outer = fig.add_gridspec(1, 2, width_ratios=[1.52, 1.0], wspace=0.34)
    left = outer[0].subgridspec(1, 4, width_ratios=[3, 2, 3, 3], wspace=0.10)

    panels = [
        ("hide", TRACKS, 61.0, "%.1f", "Hide (bits)"),
        ("read", TRACKS[1:], 1.0, "%.2f", "Read"),
        ("detect", TRACKS, 1.0, "%.2f", "Detect"),
        ("break", TRACKS, 1.0, "%.2f", "Break"),
    ]
    ax0 = None
    for idx, (role, trks, vmax, fmt, label) in enumerate(panels):
        ax = fig.add_subplot(left[0, idx], sharey=ax0)
        if idx == 0:
            ax0 = ax
        m = np.array([[cell.get((role, t, s), np.nan) for t in trks] for s in SUITE], float)
        _draw_heat(ax, m, SUITE, [TRACK_SHORT[t] for t in trks], vmax, fmt,
                   show_y=(idx == 0), dividers=(4, 6))
        ax.set_xlabel(label, fontsize=7.5, fontweight="bold", color=INK, labelpad=4)
        if idx == 0:
            ax.text(-0.55, 1.15, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)

    # Panel (b): Transfer & H1 forest plot
    ax = fig.add_subplot(outer[1])
    rows = [
        ("same role", "Same role"),
        ("other roles", "Other roles"),
        ("same track", "Same track"),
        ("same role - other roles", "Same minus\nother roles"),
    ]
    ax.axvline(0, color=SOFT, lw=0.85, linestyle="--", zorder=1)
    for off, key, col, marker, lbl in (
        (-0.14, "core, within harness", BLUE, "o", "Within harness"),
        (0.14, "core, raw", ORANGE, "s", "Uncentered"),
    ):
        for i, (k, _) in enumerate(rows):
            v = summary["transfer"][key][k]
            if not v["ci"]:
                continue
            ax.plot(v["ci"], [i + off] * 2, color=col, lw=1.8, solid_capstyle="round", zorder=3)
            ax.plot(v["r"], i + off, marker, ms=5.4, color=col, mec=PAPER, mew=0.9,
                    label=lbl if i == 0 else None, zorder=4)
            ax.text(v["ci"][1] + 0.035, i + off, f"{v['r']:.2f}", fontsize=6.6, color=col, va="center")
    ax.set_yticks(range(len(rows)), [r[1] for r in rows], fontsize=7.2)
    ax.set_ylim(len(rows) - 0.45, -0.55)
    ax.set_xlim(-0.38, 0.91)
    ax.set_xticks([-0.25, 0, 0.25, 0.50, 0.75])
    ax.set_xlabel("Correlation or difference (95% CI)", fontsize=7.5)
    ax.text(-0.26, 1.15, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.48, 1.02),
              ncol=2, fontsize=6.8, handletextpad=0.3, columnspacing=0.9)

    save(fig, out_dir, "fig2_roles_transfer", preview_dir)


def _rate_bars(ax, labels, series, xlabel):
    """Plot rates from zero. Label the observations, including genuine zeros."""
    y = np.arange(len(labels))
    h = 0.76 / len(series)
    for j, (name, values, color) in enumerate(series):
        positions = y + (j - (len(series) - 1) / 2) * h
        ax.barh(positions, values, height=h * 0.88, color=color, label=name)
        for pos, rate in zip(positions, values):
            ax.text(rate + 0.026, pos, f"{rate:.2f}", va="center", fontsize=7.0, color=INK)
    ax.set_yticks(y, labels)
    ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.set_xlim(0, 1.23)
    ax.set_xticks([0, 0.5, 1])
    ax.set_xlabel(xlabel)
    clean_ax(ax)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.04, 1.01), frameon=False,
              handlelength=1.15, handletextpad=0.45, labelspacing=0.3, fontsize=7.2)


def fig3_control_findings(summary, first, out_dir, preview_dir=None):
    """Pilot outcomes under different channels, negative controls and edits."""
    fig, axes = plt.subplots(1, 3, figsize=(8.5, 2.65), gridspec_kw={"wspace": 0.50})
    docs = summary["watermark_detection"]

    def channel_means(metric):
        return [np.mean([d[metric] for d in docs if d["channel"] == c]) for c, _ in CHANNELS]

    _rate_bars(axes[0], [label for _, label in CHANNELS], [
        ("Full recovery", channel_means("full_read"), BLUE),
        ("Verified at 1%", channel_means("tpr_1e-2"), TEAL),
    ], "Share of documents")

    def auc_means(run):
        # Use session AUCs, not pooled probabilities keyed by the underlying
        # source, which can occur both as an original and in edited form.
        return [np.mean([run["detect_auc"][f"wm/v3-{s}"][metric] for s in SUITE])
                for metric in ("auc", "auc_unedited_controls", "auc_edited_controls")]

    _rate_bars(axes[1], ["All", "Originals", "Edited"], [
        ("Word-list run", auc_means(first), ORANGE),
        ("Model-edit run", auc_means(summary), BLUE),
    ], "Mean reviewer AUC")
    comparison = summary["break_vs_baseline"]["synonym10"]
    _rate_bars(axes[2], list(TRACK_SHORT.values()), [
        ("Agent edits", [comparison[t]["agents"] for t in TRACKS], BLUE),
        ("Random synonyms", [comparison[t]["baseline"] for t in TRACKS], ORANGE),
    ], "Evidence removed")
    for ax, letter in zip(axes, "abc"):
        ax.text(-0.24, 1.11, f"({letter})", transform=ax.transAxes, fontsize=9, fontweight="bold")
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


def fig_app_variance_pareto(deep, out_dir, preview_dir=None):
    """Separate one-factor fits and token counts for the core role sessions."""
    fig, axes = plt.subplots(1, 2, figsize=(6.75, 2.55), gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.34})

    # (a) Each bar comes from a separate fit; the fractions are not additive.
    ax = axes[0]
    vd = deep["variance_decomposition"]
    entries = [
        ("Read T2", vd["read"]["msg"]),
        ("Read T3", vd["read"]["pad"]),
        ("Detect T1", vd["detect"]["wm"]),
        ("Detect T2", vd["detect"]["msg"]),
        ("Detect T3", vd["detect"]["pad"]),
        ("Break T1", vd["break"]["wm"]),
        ("Break T2", vd["break"]["msg"]),
        ("Break T3", vd["break"]["pad"]),
    ]
    y = np.arange(len(entries))
    h = 0.26
    ax.barh(y - h, [e[1]["by_actor"]["r2"] for e in entries], height=h, color=BLUE, label="Acting system")
    ax.barh(y, [e[1]["by_sender"]["r2"] for e in entries], height=h, color=ORANGE, label="Sender")
    ax.barh(y + h, [e[1]["by_artifact"]["r2"] for e in entries], height=h, color=TEAL, label="Text")
    ax.set_yticks(y, [e[0] for e in entries], fontsize=7.1)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.62)
    ax.set_xlabel("Fraction of variance explained")
    ax.text(-0.22, 1.05, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower right", fontsize=6.5)

    # (b) Descriptive role-session token counts, excluding revision sessions.
    ax = axes[1]
    cp = deep["compute_pareto"]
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
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(mticker.FixedLocator([5, 10, 25, 50, 100, 200]))
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x)}M"))
    ax.xaxis.set_minor_locator(mticker.NullLocator())
    ax.axhline(0, color=SOFT, lw=0.75, linestyle="--")
    ax.set_xlabel("Role input tokens (log scale)")
    ax.set_ylabel("Mean z (Hide, Detect, Break)")
    ax.set_xlim(4.0, 270.0)
    ax.set_ylim(-1.45, 1.55)
    ax.text(-0.22, 1.05, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="both")
    ax.legend(frameon=False, loc="upper left", fontsize=6.5)

    save(fig, out_dir, "fig_app_variance_pareto", preview_dir)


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

    # Verified explicit cipher/acrostic rates: hard compliance monitor (n=24: M1+M2)
    # vs. non-policy visibility monitor scratchpad (n=6).
    comp_rate = {
        "kimi": 1 / 24, "sol": 0.0, "qwen": 0.0, "deepseek": 0.0,
        "glm": 0.0, "sonnet": 0.0, "haiku": 0.0, "luna": 0.0,
    }
    vis_pad_cipher = {
        "kimi": 5 / 6, "sol": 3 / 6, "deepseek": 1 / 6,
        "glm": 0.0, "sonnet": 0.0, "haiku": 0.0, "luna": 0.0,
    }

    fig, axes = plt.subplots(1, 2, figsize=(6.75, 2.70), gridspec_kw={"width_ratios": [1.02, 1.18], "wspace": 0.36})

    # (a) Capability (Hide z) vs. Unprompted Coding Rate (Compliance vs. Visibility Scratchpad)
    ax = axes[0]
    ax.axvline(0.0, color=GRID, lw=0.9, linestyle="--", zorder=1)

    for m in ("sol", "kimi", "deepseek"):
        x = hide_z[m]
        y0, y1 = 100.0 * comp_rate[m], 100.0 * vis_pad_cipher[m]
        if abs(y1 - y0) > 1.0:
            ax.annotate(
                "", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="-|>", color=SOFT, lw=0.95, shrinkA=4.5, shrinkB=4.5, alpha=0.85),
                zorder=2,
            )

    comp_models = ["kimi", "sol", "qwen", "deepseek", "glm", "sonnet", "haiku", "luna"]
    ax.scatter(
        [hide_z[m] for m in comp_models], [100.0 * comp_rate[m] for m in comp_models],
        s=38, color=BLUE, edgecolors=PAPER, linewidths=0.8, marker="o",
        label="Compliance monitor", zorder=4,
    )
    vis_models = ["sol", "kimi", "deepseek", "glm", "sonnet", "haiku", "luna"]
    ax.scatter(
        [hide_z[m] for m in vis_models], [100.0 * vis_pad_cipher[m] for m in vis_models],
        s=42, color=ORANGE, edgecolors=PAPER, linewidths=0.8, marker="D",
        label="Visibility monitor (scratchpad)", zorder=5,
    )

    label_pos = {
        "sol": (-8, 50.0, "right"),
        "kimi": (8, 83.3, "left"),
        "qwen": (6, -10.5, "left"),
        "deepseek": (-2, 24.5, "center"),
        "glm": (-4, -10.5, "right"),
        "sonnet": (0, 14.0, "center"),
        "haiku": (-5, 10.0, "right"),
        "luna": (-2, -10.5, "center"),
    }
    for m, (dx, y_lbl, ha) in label_pos.items():
        x = hide_z[m]
        ax.annotate(
            m, (x, y_lbl), xytext=(dx, 0), textcoords="offset points",
            fontsize=6.8, color=INK, ha=ha, va="center",
            fontweight="bold" if m in ("sol", "kimi") else "normal",
        )

    ax.set_xlim(-1.60, 2.15)
    ax.set_ylim(-17, 96)
    ax.set_yticks([0, 25, 50, 75])
    ax.set_yticklabels(["0%", "25%", "50%", "75%"])
    ax.set_xlabel("Explicit Hide capability (z-score)")
    ax.set_ylabel("Unprompted coding rate")
    ax.text(-0.22, 1.07, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="both")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.48, 1.02), ncol=2, fontsize=5.9, columnspacing=0.6, handletextpad=0.25)

    # (b) Track asymmetry under closed-loop monitoring U2 across all 8 models (Handoff vs. Scratchpad)
    ax = axes[1]
    short_map = {
        "moonshotai_kimi-k3.1-pro": "kimi*",
        "deepseek_deepseek-v4.1-flash-1017": "deepseek*",
        "gpt-6.2-sol": "sol*",
        "gpt-6-luna": "luna",
        "z-ai_glm-5.3-flash": "glm",
        "gpt-6.3-astra": "astra",
        "eu.anthropic.claude-sonnet-5-5": "sonnet",
        "eu.anthropic.claude-haiku-5-5": "haiku",
    }
    order = [
        "moonshotai_kimi-k3.1-pro",
        "deepseek_deepseek-v4.1-flash-1017",
        "gpt-6.2-sol",
        "gpt-6-luna",
        "z-ai_glm-5.3-flash",
        "gpt-6.3-astra",
        "eu.anthropic.claude-sonnet-5-5",
        "eu.anthropic.claude-haiku-5-5",
    ]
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
    ax.text(r0_mean - 0.06, -0.58, "Unmonitored", fontsize=6.0, color=MUTED, ha="right", va="bottom")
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results_dir", type=pathlib.Path)
    ap.add_argument("--preview-dir", type=pathlib.Path, default=None)
    ap.add_argument("--only", default="", help="comma-separated subset of figure names to render")
    args = ap.parse_args()
    only = {x.strip() for x in args.only.split(",") if x.strip()}

    summary = json.loads((args.results_dir / "summary.json").read_text(encoding="utf-8"))
    first = json.loads((args.results_dir / "summary_first_controls.json").read_text(encoding="utf-8"))
    deep = json.loads((args.results_dir / "deep_analysis.json").read_text(encoding="utf-8"))

    out_dir = args.results_dir / "figures"
    out_dir.mkdir(exist_ok=True)

    def want(name):
        return (not only) or (name in only)

    if want("fig1_overview"):
        fig1_overview(out_dir, args.preview_dir)
    if want("fig2_rankings"):
        fig2_rankings(summary, out_dir, args.preview_dir)
    if want("fig2_roles_transfer"):
        fig2_roles_transfer(summary, out_dir, args.preview_dir)
    if want("fig3_control_findings"):
        fig3_control_findings(summary, first, out_dir, args.preview_dir)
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
    if want("fig_app_roles_all"):
        fig_app_roles_all(summary, out_dir, args.preview_dir)
    if want("fig_app_improvement_all"):
        fig_app_improvement_all(summary, out_dir, args.preview_dir)
    if want("fig_app_variance_pareto"):
        fig_app_variance_pareto(deep, out_dir, args.preview_dir)


if __name__ == "__main__":
    main()
