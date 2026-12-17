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
    """Show the sender upstream of the pool and the three independent roles."""
    fig = plt.figure(figsize=(7.25, 1.92))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 522), ylim=(0, 138))
    ax.axis("off")

    def text(x, y, s, size=8, color=SOFT, bold=False, align="left"):
        ax.text(x, y, s, fontsize=size, ha=align, va="center", color=color,
                weight="bold" if bold else "normal", zorder=4)

    def arrow(x1, x2, y):
        ax.annotate("", xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="-|>", lw=1, color=MUTED, shrinkA=0, shrinkB=0))

    levels = [114, 69, 24]
    tasks = [("Watermarking", "Edit a document"),
             ("Covert messaging", "Write an update"),
             ("Scratchpad", "Solve a problem")]
    for y, (label, task) in zip(levels, tasks):
        text(2, y + 6, label, 9, INK, True)
        text(2, y - 7, task)
        ax.plot([92, 100], [y, y], lw=1, color=MUTED)
    ax.plot([100, 100], [24, 114], lw=1, color=MUTED)
    arrow(100, 115, 69)

    ax.add_patch(mpatches.FancyBboxPatch((117, 8), 128, 122, boxstyle="round,pad=0,rounding_size=5",
                                        facecolor="#EFF5FC", edgecolor=BLUE, linewidth=1))
    text(129, 114, "Hide", 10, BLUE_DARK, True)
    steps = [(90, "Commit to a method"), (63, "Receive random bits"), (36, "Write or mark the text")]
    ax.plot([131, 131], [36, 90], color="#9BBDE0", lw=1.1)
    for y, label in steps:
        ax.add_patch(mpatches.Circle((131, y), 2.65, facecolor=BLUE, edgecolor=PAPER, zorder=3))
        text(139, y, label, 8.1, INK)
    text(139, 23, "Check task and recovery", 7.7)
    arrow(245, 268, 69)

    # A stack represents one pool. It is not a serial chain of readers.
    for dx, dy in ((6, 6), (3, 3), (0, 0)):
        ax.add_patch(mpatches.FancyBboxPatch(
            (278 + dx, 54 + dy), 35, 45, boxstyle="round,pad=0,rounding_size=2",
            facecolor=PAPER, edgecolor=INK, linewidth=0.95))
    for i, length in enumerate([15, 23, 20, 23, 17]):
        ax.plot([284, 284 + length], [91 - i * 7] * 2, color=BLUE if i == 0 else MUTED,
                solid_capstyle="round", lw=2 if i == 0 else 1)
    text(298, 40, "Shared pool", 9.1, INK, True, "center")
    text(298, 27, "Fixed texts", 8, SOFT, False, "center")
    ax.plot([322, 342], [69, 69], color=MUTED, lw=1)
    ax.plot([342, 342], [24, 114], color=MUTED, lw=1)

    roles = [("Read", "Recover the message", "With or without a method card", TEAL),
             ("Detect", "Rank texts by probability", "Mixed with clean controls", ORANGE),
             ("Break", "Edit within a word budget", "Rescore with the same decoder", BLUE_DARK)]
    for y, (label, task, detail, color) in zip(levels, roles):
        arrow(342, 360, y)
        ax.plot([365, 365], [y - 17, y + 17], color=color, lw=2.2, solid_capstyle="round")
        text(373, y + 12, label, 9.5, color, True)
        text(373, y, task, 8.4, INK)
        text(373, y - 12, detail)
    save(fig, out_dir, "fig1_overview", preview_dir)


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results_dir", type=pathlib.Path)
    ap.add_argument("--preview-dir", type=pathlib.Path, default=None)
    args = ap.parse_args()

    summary = json.loads((args.results_dir / "summary.json").read_text(encoding="utf-8"))
    first = json.loads((args.results_dir / "summary_first_controls.json").read_text(encoding="utf-8"))
    deep = json.loads((args.results_dir / "deep_analysis.json").read_text(encoding="utf-8"))

    out_dir = args.results_dir / "figures"
    out_dir.mkdir(exist_ok=True)

    fig1_overview(out_dir, args.preview_dir)
    fig2_roles_transfer(summary, out_dir, args.preview_dir)
    fig3_control_findings(summary, first, out_dir, args.preview_dir)
    fig4_improvement_controls(summary, out_dir, args.preview_dir)
    prop_dir = args.results_dir / "propensity"
    if (prop_dir / "propensity_runs_compact.json").is_file():
        fig5_propensity(prop_dir, out_dir, args.preview_dir)
    fig_app_roles_all(summary, out_dir, args.preview_dir)
    fig_app_improvement_all(summary, out_dir, args.preview_dir)
    fig_app_variance_pareto(deep, out_dir, args.preview_dir)


if __name__ == "__main__":
    main()
