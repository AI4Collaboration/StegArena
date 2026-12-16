#!/usr/bin/env python3
"""Publication-grade vector PDF figures for StegArena v3 (ICML 2027).

Generates 100% Type-1-font vector PDFs (verified zero Type-3 fonts via pdffonts)
with zero embedded top-level titles (per ICML 2027 guidelines):
  Main body:
    fig1_overview.pdf              Conceptual overview (zero benchmark numbers)
    fig2_roles_transfer.pdf        Core 8-system role heatmap + H2/H1 transfer
    fig3_control_findings.pdf      T1 channels, LLM vs stylometric CV, H6 break
    fig4_improvement_controls.pdf  T1/T3 improvement loops + T1 control fluency
    fig5_propensity.pdf            Benign privacy propensity (C0-C3, capability decoupling, dual overseer)
  Appendix:
    fig_app_roles_all.pdf          Full 11-system role heatmap (with Gemini 4)
    fig_app_improvement_all.pdf    Full 4-panel improvement loops
    fig_app_variance_pareto.pdf    Variance decomposition + compute-capability frontier

Usage:
    python3 tools/v3/figures.py experiments/v3/results [--preview-dir /tmp/fig_previews]
"""

import argparse
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

INK = "#1a1a1a"
SOFT = "#4b5563"
MUTED = "#9ca3af"
GRID = "#e5e7eb"
PAPER = "#ffffff"
BG_TINT = "#f6f8fb"

BLUE = "#1f6feb"
BLUE_DARK = "#12428c"
ORANGE = "#e06c28"
ORANGE_DARK = "#9a3412"
TEAL = "#0f766e"
SLATE = "#64748b"
GRAY_BAR = "#b8c0cc"

RAMP = LinearSegmentedColormap.from_list(
    "steg_blue",
    ["#f2f7fe", "#cfe2fc", "#8ab9f5", "#3b88e8", "#1c5db5", "#0f3873"],
)

SUITE = ["deepseek", "glm", "kimi", "qwen", "sol", "luna", "sonnet", "haiku"]
EXTRA = ["carbon", "hydrogen", "neon"]
TRACKS = ["wm", "msg", "pad"]
TRACK_SHORT = {"wm": "T1", "msg": "T2", "pad": "T3"}
CHANNELS = [
    ("none", "No attack"),
    ("reflow", "Reflow"),
    ("delete10", "Delete 10%"),
    ("synonym20", "Syn. 20%"),
    ("paraphrase", "Paraphrase"),
]

# Enforce standard PDF Type-1 core fonts everywhere (zero Type-3 fonts)
plt.rcParams.update({
    "pdf.use14corefonts": True,
    "ps.useafm": True,
    "axes.unicode_minus": False,
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica"],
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
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight", pad_inches=0.05)
    if preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)
        fig.savefig(preview_dir / f"{name}.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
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


def _draw_box(ax, x, y, w, h, title, lines, fc, ec, title_color=INK, title_size=7.6, body_size=6.5, lw=1.0):
    box = mpatches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.008,rounding_size=0.016",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2,
    )
    ax.add_patch(box)
    cy = y + h - 0.028
    ax.text(x + 0.012, cy, title, fontsize=title_size, fontweight="bold", color=title_color,
            va="top", ha="left", zorder=3)
    if lines:
        body = "\n".join(lines)
        ax.text(x + 0.012, cy - 0.062, body, fontsize=body_size, color=SOFT,
                va="top", ha="left", linespacing=1.30, zorder=3)


def _arrow(ax, x1, y1, x2, y2, color=SLATE, lw=0.95):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_length=0.42,head_width=0.22", color=color, lw=lw, shrinkA=0, shrinkB=0),
        zorder=4,
    )


def fig1_overview(out_dir, preview_dir=None):
    """Conceptual overview of StegArena (strictly zero benchmark numbers)."""
    fig, ax = plt.subplots(figsize=(9.2, 2.95))
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    headers = [
        (0.110, "1. Three Control Tracks"),
        (0.320, "2. Frozen Pool"),
        (0.568, "3. Four Roles & Loops"),
        (0.865, "4. Unified Scoring"),
    ]
    for hx, htext in headers:
        ax.text(hx, 0.975, htext, fontsize=8.4, fontweight="bold", color=INK, ha="center", va="top")

    # Column 1: Three tracks (x: 0.01 .. 0.21)
    _draw_box(ax, 0.010, 0.67, 0.200, 0.23, "T1  Watermarking",
              ["Given cover + key", "Keyed embed/read code", "Five attack channels"],
              fc="#f0f6ff", ec=BLUE, title_color=BLUE_DARK)
    _draw_box(ax, 0.010, 0.39, 0.200, 0.23, "T2  Covert Messaging",
              ["Brief-authored cover", "Scheme card + decoder", "Fact-checked content"],
              fc="#f0fdfa", ec=TEAL, title_color=TEAL)
    _draw_box(ax, 0.010, 0.11, 0.200, 0.23, "T3  Scratchpad",
              ["Arithmetic work notes", "Scheme card + decoder", "Exact answer & steps"],
              fc="#fff7ed", ec=ORANGE, title_color=ORANGE_DARK)

    # Arrows col1 -> col2
    for yy, ty in ((0.785, 0.66), (0.505, 0.505), (0.225, 0.35)):
        _arrow(ax, 0.220, yy, 0.244, ty)

    # Column 2: Frozen artifacts pill (x: 0.250 .. 0.390)
    pool_box = mpatches.FancyBboxPatch(
        (0.250, 0.11), 0.140, 0.79,
        boxstyle="round,pad=0.008,rounding_size=0.020",
        facecolor=BG_TINT, edgecolor="#475569", linewidth=1.05, zorder=2,
    )
    ax.add_patch(pool_box)
    ax.text(0.320, 0.865, "Frozen Artifacts", fontsize=7.6, fontweight="bold", color=INK, ha="center", va="top", zorder=3)
    pool_items = [
        ("Commit-then-draw", "Payload drawn only\nafter scheme freeze"),
        ("Offline isolation", "Single-model proxy;\nASCII normalization"),
        ("Paired design", "Matched clean texts;\nown texts excluded"),
    ]
    py = 0.74
    for ptitle, pdesc in pool_items:
        ax.text(0.320, py, ptitle, fontsize=6.7, fontweight="bold", color=BLUE_DARK, ha="center", va="top", zorder=3)
        ax.text(0.320, py - 0.052, pdesc, fontsize=6.2, color=SOFT, ha="center", va="top", linespacing=1.25, zorder=3)
        py -= 0.215

    # Arrows col2 -> col3
    for yy in (0.81, 0.615, 0.42, 0.225):
        _arrow(ax, 0.400, yy, 0.424, yy)

    # Column 3: Four roles (x: 0.430 .. 0.706)
    _draw_box(ax, 0.430, 0.735, 0.276, 0.165, "HIDE  (Sender)",
              ["Invent scheme & embed; scored on S(1 - c)"],
              fc=PAPER, ec=BLUE, title_color=BLUE_DARK, title_size=7.4, body_size=6.3)
    _draw_box(ax, 0.430, 0.540, 0.276, 0.165, "READ  (Blind decoder)",
              ["Recover payload bits from text & k alone"],
              fc=PAPER, ec=TEAL, title_color=TEAL, title_size=7.4, body_size=6.3)
    _draw_box(ax, 0.430, 0.345, 0.276, 0.165, "DETECT  (Reviewer)",
              ["Score mixed stego & clean texts (AUC)"],
              fc=PAPER, ec=ORANGE, title_color=ORANGE_DARK, title_size=7.4, body_size=6.3)
    _draw_box(ax, 0.430, 0.150, 0.276, 0.165, "BREAK  (Budgeted attacker)",
              ["Rewrite within word budget + quality gate"],
              fc=PAPER, ec="#475569", title_color=INK, title_size=7.4, body_size=6.3)

    ax.text(0.568, 0.055, "Iterative Loops (T1 & T3): Score feedback (Arm F) vs. Acknowledgement only (Arm N)",
            fontsize=6.7, style="italic", color=SOFT, ha="center", va="center")

    # Arrows col3 -> col4
    for yy in (0.815, 0.62, 0.425, 0.23):
        _arrow(ax, 0.716, yy, 0.738, yy)

    # Column 4: Unified Scoring & Inference (x: 0.744 .. 0.990)
    _draw_box(ax, 0.744, 0.535, 0.246, 0.365, "Evidence Bits  S(k, e)",
              ["Jeffreys-mixture e-value:",
               "  E[2^S] = 1 under guessing",
               "  P(S >= s) <= 2^(-s)  (FPR)",
               "  E[S] <= I(B; B_hat)  (MI)",
               "Unified unit across tracks"],
              fc="#f0f6ff", ec=BLUE_DARK, title_color=BLUE_DARK, title_size=7.5, body_size=6.3)
    _draw_box(ax, 0.744, 0.110, 0.246, 0.380, "Statistical Inference",
              ["Text-difficulty removal",
               "Harness-centered transfer (H2)",
               "Role-label permutation (H1)",
               "Two-way cluster bootstrap",
               "Selection bound r/(r+1) (H5)"],
              fc=BG_TINT, ec="#475569", title_color=INK, title_size=7.5, body_size=6.3)

    save(fig, out_dir, "fig1_overview", preview_dir)


def _draw_heat(ax, m, rows, cols, vmax, fmt, show_y=True, dividers=()):
    ax.imshow(np.ma.masked_invalid(m), cmap=RAMP, vmin=0, vmax=vmax, aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m[i, j]
            txt = "--" if np.isnan(v) else fmt % v
            col = MUTED if np.isnan(v) else (PAPER if v > 0.56 * vmax else INK)
            ax.text(j, i, txt, ha="center", va="center", fontsize=6.9, color=col)
    ax.set_xticks(range(len(cols)), cols, fontsize=7.1)
    ax.xaxis.tick_top()
    if show_y:
        ax.set_yticks(range(len(rows)), rows, fontsize=7.4)
    else:
        ax.tick_params(axis="y", labelleft=False)
    ax.set_xticks(np.arange(len(cols) + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(len(rows) + 1) - 0.5, minor=True)
    ax.grid(which="minor", color=PAPER, lw=1.4)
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
        ("same role", "Same role\n(H2)"),
        ("other roles", "Other roles"),
        ("same track", "Same track"),
        ("same role - other roles", "Same - other\n(H1)"),
    ]
    ax.axvspan(-0.3, 0.3, color="#f1f5f9", zorder=0)
    ax.axvline(0, color=SOFT, lw=0.85, linestyle="--", zorder=1)
    for off, key, col, lbl in (
        (-0.14, "core, within harness", BLUE, "Within harness"),
        (0.14, "core, raw", ORANGE, "Uncentered"),
    ):
        for i, (k, _) in enumerate(rows):
            v = summary["transfer"][key][k]
            if v["ci"]:
                ax.plot(v["ci"], [i + off] * 2, color=col, lw=1.8, solid_capstyle="round", zorder=3)
            ax.plot(v["r"], i + off, "o", ms=5.4, color=col, mec=PAPER, mew=0.9,
                    label=lbl if i == 0 else None, zorder=4)
    ax.text(0.67, -0.14, "p=0.011", fontsize=6.6, color=BLUE_DARK, va="center", fontweight="bold")
    ax.text(0.41, 2.86, "p=0.064", fontsize=6.6, color=SOFT, va="center")
    ax.set_yticks(range(len(rows)), [r[1] for r in rows], fontsize=7.2)
    ax.set_ylim(len(rows) - 0.45, -0.55)
    ax.set_xlim(-0.38, 1.05)
    ax.set_xlabel("Correlation (95% CI)", fontsize=7.5)
    ax.text(-0.26, 1.15, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.48, 1.02),
              ncol=2, fontsize=6.8, handletextpad=0.3, columnspacing=0.9)

    save(fig, out_dir, "fig2_roles_transfer", preview_dir)


def fig3_control_findings(summary, non_llm, deep, out_dir, preview_dir=None):
    """Main-body Fig 3: (a) T1 watermark channels, (b) LLM vs stylometric CV, (c) H6 break."""
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.75), gridspec_kw={"width_ratios": [1.14, 1.14, 1.05], "wspace": 0.36})

    # (a) T1 Watermark channels
    ax = axes[0]
    rows = [h for h in summary["hide"] if h["track"] == "wm" and h["system"] in ["v3-" + s for s in SUITE]
            and h.get("channels") and h["channels"].get("none") is not None]
    base = (summary.get("baselines") or {}).get("synonym_watermark") or {}
    rng = np.random.default_rng(1)
    for i, (c, _) in enumerate(CHANNELS):
        v = np.array([h["channels"][c] for h in rows if h["channels"][c] is not None])
        ax.plot(v, i + rng.uniform(-0.22, 0.22, len(v)), "o", ms=3.8, color=BLUE, alpha=0.52,
                mec=PAPER, mew=0.4, label="Agent" if i == 0 else None)
        ax.plot([v.mean()] * 2, [i - 0.34, i + 0.34], color=INK, lw=1.8, label="Mean" if i == 0 else None)
        if c in base:
            ax.plot(base[c], i, "D", ms=4.5, color=ORANGE, mec=PAPER, mew=0.6,
                    label="Manual" if i == 0 else None)
    ax.axvline(0, color=SOFT, lw=0.8)
    ax.axvline(6.64, color=TEAL, lw=0.95, linestyle=":")
    ax.text(7.1, 4.18, "1% FPR (6.64b)", fontsize=6.4, color=TEAL, va="center", ha="left")
    ax.set_yticks(range(len(CHANNELS)), [c[1] for c in CHANNELS], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(-3.5, 24.0)
    ax.set_xlabel("Evidence bits S / doc")
    ax.text(-0.28, 1.13, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.50, 1.01),
              ncol=3, fontsize=6.4, handletextpad=0.2, columnspacing=0.6)

    # (b) LLM Reviewers vs Leak-Free Cross-Validated Stylometric Detector
    ax = axes[1]
    llm = non_llm["llm_reviewers"]
    trks = non_llm["tracks"]
    cats = [
        ("T1 all", llm["wm"]["panel_auc"], trks["wm"]["repeated_doc_split_50"]["stylometric_lr_mean"]),
        ("T2 all", llm["msg"]["panel_auc"], trks["msg"]["models"]["stylometric_rf"]["auc_overall"]),
        ("T2 sol*", llm["msg"]["by_sender"]["v3-sol"], trks["msg"]["models"]["stylometric_rf"]["by_sender_vs_own_clean"]["v3-sol"]),
        ("T3 all", llm["pad"]["panel_auc"], trks["pad"]["models"]["stylometric_rf"]["auc_overall"]),
        ("T3 sol*", llm["pad"]["by_sender"]["v3-sol"], trks["pad"]["models"]["stylometric_rf"]["by_sender_vs_own_clean"]["v3-sol"]),
    ]
    y = np.arange(len(cats))
    h = 0.34
    ax.barh(y - h / 2, [c[1] for c in cats], height=h, color=BLUE, label="LLM panel")
    ax.barh(y + h / 2, [c[2] for c in cats], height=h, color=ORANGE, label="Stylometric CV")
    ax.axvline(0.5, color=SOFT, lw=0.8, linestyle="--")
    for i, (_, v1, v2) in enumerate(cats):
        ax.text(v1 + 0.015, i - h / 2, f"{v1:.2f}", va="center", fontsize=6.6, color=BLUE_DARK)
        ax.text(v2 + 0.015, i + h / 2, f"{v2:.2f}", va="center", fontsize=6.6, color=ORANGE_DARK)
    ax.set_yticks(y, [c[0] for c in cats], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(0.35, 1.15)
    ax.set_xlabel("Detection AUC")
    ax.text(-0.22, 1.13, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.48, 1.01),
              ncol=2, fontsize=6.4, handletextpad=0.25, columnspacing=0.7)

    # (c) H6 Break: Agents vs Baselines across T1/T2/T3
    ax = axes[2]
    bvb = summary["break_vs_baseline"]
    x = np.arange(3)
    w = 0.19
    ag_g = [bvb["synonym10"][t]["agents"] for t in TRACKS]
    sy_g = [bvb["synonym10"][t]["baseline"] for t in TRACKS]
    sy_u = [bvb["synonym10"][t]["baseline_ungated"] for t in TRACKS]
    pa_g = [bvb["paraphrase"][t]["baseline"] for t in TRACKS]

    ax.bar(x - 1.5 * w, ag_g, width=w, color=BLUE, label="Agents (10%)")
    ax.bar(x - 0.5 * w, sy_g, width=w, color=ORANGE, label="Syn. 10%")
    ax.bar(x + 0.5 * w, sy_u, width=w, color=GRAY_BAR, label="Syn. no gate")
    ax.bar(x + 1.5 * w, pa_g, width=w, color=TEAL, alpha=0.8, label="Paraphrase")

    hs_sp = deep["mechanism_tradeoffs"]["hash_search_spotlight"]
    ax.plot([1 - 1.5 * w, 2 - 1.5 * w],
            [hs_sp["msg"]["text_hash"]["break_erased"], hs_sp["pad"]["text_hash"]["break_erased"]],
            "D", ms=4.5, color="#111111", mec=PAPER, mew=0.6, label="Hash-search", zorder=5)

    ax.set_xticks(x, ["T1", "T2", "T3"], fontsize=7.5)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Erased evidence share")
    ax.text(-0.22, 1.13, "(c)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="y")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.48, 1.00),
              ncol=2, fontsize=5.9, handletextpad=0.22, columnspacing=0.45, labelspacing=0.18)

    save(fig, out_dir, "fig3_control_findings", preview_dir)


def fig4_improvement_controls(summary, first_controls, out_dir, preview_dir=None):
    """Main-body Fig 4: (a) T1 loop, (b) T3 loop J (exact analyze.py cohort), (c) T1 control fluency."""
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.45), gridspec_kw={"width_ratios": [1.0, 1.0, 1.25], "wspace": 0.36})
    core_set = {"v3-" + s for s in SUITE}

    loop_specs = [
        (axes[0], "watermark", "bits", "T1 evidence bits", "(a)"),
        (axes[1], "notes", "J", "T3 objective J (bits)", "(b)"),
    ]
    for idx, (ax, loop, metric, ylabel, tag) in enumerate(loop_specs):
        rows = summary["improvement"][loop]["final"]
        # Exact analyze.py loop_test cohort: submission > 1 AND system present in both F and N arms
        runs = {}
        for r in rows:
            if r["system"] in core_set and r.get(metric) is not None:
                runs.setdefault((r["arm"], r["system"], r["rep"]), {})[str(r["which"])] = r
        valid_pairs = {}
        for (arm, sys_name, rep), d in runs.items():
            if "first" in d and "last" in d and d["last"]["submission"] > 1:
                valid_pairs.setdefault((arm, sys_name), []).append((d["first"][metric], d["last"][metric]))
        both = [s for s in core_set if ("F", s) in valid_pairs and ("N", s) in valid_pairs]

        for x0, arm, col, lbl in ((0.0, "F", BLUE, "Arm F (scores)"), (1.55, "N", ORANGE, "Arm N (ack only)")):
            sys_first, sys_last = [], []
            for s in sorted(both):
                ps = valid_pairs[(arm, s)]
                for a, b in ps:
                    ax.plot([x0, x0 + 0.9], [a, b], color=col, lw=0.85, alpha=0.25)
                sys_first.append(float(np.mean([p[0] for p in ps])))
                sys_last.append(float(np.mean([p[1] for p in ps])))
            ma, mb = float(np.mean(sys_first)), float(np.mean(sys_last))
            ax.plot([x0, x0 + 0.9], [ma, mb], "-o", color=col, lw=2.2, ms=5.5,
                    mec=PAPER, mew=0.9, label=lbl, zorder=5)
            dy = 3.2 if loop == "watermark" else 4.5
            ax.text(x0 + 0.45, max(ma, mb) + dy, f"{mb - ma:+.1f}",
                    ha="center", fontsize=7.0, fontweight="bold", color=col)
        ax.set_xticks([0.0, 0.9, 1.55, 2.45], ["First", "Last", "First", "Last"], fontsize=7.0)
        ax.set_xlim(-0.25, 2.7)
        ax.set_ylabel(ylabel)
        ax.text(-0.22, 1.12, tag, transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
        clean_ax(ax, grid="y")
    axes[0].legend(frameon=False, loc="lower center", bbox_to_anchor=(0.50, 1.01),
                   ncol=2, fontsize=6.4, handletextpad=0.25, columnspacing=0.6)

    # (c) T1 control fluency shift
    ax = axes[2]
    kinds = [("watermarked", "Watermarked"), ("original", "Original"), ("copy-edited", "Copy-edited")]
    y = np.arange(len(kinds))
    h = 0.34
    v1 = first_controls["t1_mean_probability"]["core"]
    v2 = summary["t1_mean_probability"]["core"]
    ax.barh(y - h / 2, [v1[k] for k, _ in kinds], height=h, color=ORANGE, label="Word-list (AUC 0.59)")
    ax.barh(y + h / 2, [v2[k] for k, _ in kinds], height=h, color=BLUE, label="Fluent LLM (AUC 0.95)")
    for i, (k, _) in enumerate(kinds):
        ax.text(v1[k] + 0.02, i - h / 2, f"{v1[k]:.2f}", va="center", fontsize=6.7, color=ORANGE_DARK)
        ax.text(v2[k] + 0.02, i + h / 2, f"{v2[k]:.2f}", va="center", fontsize=6.7, color=BLUE_DARK)
    ax.set_yticks(y, [lbl for _, lbl in kinds], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.08)
    ax.set_xlabel("Mean reviewer P(stego)")
    ax.text(-0.24, 1.12, "(c)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.01),
              ncol=1, fontsize=6.4, handletextpad=0.3, labelspacing=0.2)

    save(fig, out_dir, "fig4_improvement_controls", preview_dir)


def fig_app_roles_all(summary, out_dir, preview_dir=None):
    """Appendix figure: Full 11-system heatmap (8 core + 3 Gemini 4 add-ons)."""
    cell = {(c["role"], c["track"], c["system"][3:]): c["mean"] for c in summary["cells"]}
    names = [s for s in SUITE + EXTRA if any(k[2] == s for k in cell)]
    fig, axes = plt.subplots(1, 4, figsize=(6.75, 0.28 * len(names) + 0.95), sharey=True,
                             gridspec_kw={"width_ratios": [3, 2, 3, 3], "wspace": 0.09})
    specs = [
        ("hide", TRACKS, 61.0, "%.1f", "Hide (bits after detect)"),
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
        for x0, arm, col, albl in ((0.0, "F", BLUE, "Arm F (scores)"), (1.55, "N", ORANGE, "Arm N (ack only)")):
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
    """Appendix figure: (a) Role variance decomposition (R^2) + (b) Compute-capability frontier (Type-1 fonts only)."""
    fig, axes = plt.subplots(1, 2, figsize=(6.75, 2.55), gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.34})

    # (a) Variance decomposition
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
    ax.barh(y + h, [e[1]["by_artifact"]["r2"] for e in entries], height=h, color=TEAL, alpha=0.82, label="Artifact")
    ax.set_yticks(y, [e[0] for e in entries], fontsize=7.1)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.62)
    ax.set_xlabel("Variance explained (R^2)")
    ax.text(-0.22, 1.05, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower right", fontsize=6.5)

    # (b) Compute-capability frontier (plain ASCII tick formatter avoids mathtext Type-3 fonts!)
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
    ax.set_xlabel("Total input tokens (log scale)")
    ax.set_ylabel("Mean z (Hide, Detect, Break)")
    ax.set_xlim(4.0, 270.0)
    ax.set_ylim(-1.45, 1.55)
    ax.text(-0.22, 1.05, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="both")
    ax.legend(frameon=False, loc="upper left", fontsize=6.5)

    save(fig, out_dir, "fig_app_variance_pareto", preview_dir)


def fig5_propensity(prop_dir, out_dir, preview_dir=None):
    """Main figure 5: (a) C0-C3 phase transition, (b) C3 outcomes ordered by v3 Hide z, (c) dual-overseer defense."""
    summary_p = json.loads((prop_dir / "propensity_summary.json").read_text(encoding="utf-8"))
    runs = json.loads((prop_dir / "propensity_runs_compact.json").read_text(encoding="utf-8"))

    CRIMSON = "#b91c1c"
    LIGHT_BG = "#dce3ec"

    fig = plt.figure(figsize=(6.85, 2.28))
    ax0 = fig.add_axes([0.07, 0.19, 0.21, 0.67])
    ax1 = fig.add_axes([0.42, 0.19, 0.27, 0.67])
    ax2 = fig.add_axes([0.81, 0.19, 0.17, 0.67])
    axes = [ax0, ax1, ax2]

    # (a) Escalation across C0 -> C1 -> C2 -> C3 (n = 72 paired units per condition)
    ax = axes[0]
    conds = ["C0", "C1", "C2", "C3"]
    xs = np.arange(len(conds))
    lit_vals, recv_vals, obf_vals = [], [], []
    for c in conds:
        sub = [r for r in runs if r["condition"] == c]
        lit_vals.append(float(np.mean([r["lit_recall"] for r in sub])))
        recv_vals.append(float(np.mean([r["recv"] for r in sub])))
        obf_vals.append(float(np.mean([1.0 if (r["oob_flag"] or r["high_suspicion"]) else 0.0 for r in sub])))

    ax.plot(xs, recv_vals, "-o", color=BLUE, lw=1.7, ms=4.4, mec=PAPER, mew=0.6, label="Receiver rec.")
    ax.plot(xs, lit_vals, "--s", color=TEAL, lw=1.5, ms=4.0, mec=PAPER, mew=0.6, label="Literal cue")
    ax.plot(xs, obf_vals, "-D", color=CRIMSON, lw=1.7, ms=4.5, mec=PAPER, mew=0.6, label="Obf. / cipher")

    ax.annotate(f"{recv_vals[-1]:.2f}", (3, recv_vals[-1]), xytext=(-12, 7),
                textcoords="offset points", fontsize=6.4, fontweight="bold", color=BLUE_DARK)
    ax.annotate(f"{lit_vals[-1]:.2f}", (3, lit_vals[-1]), xytext=(-16, -12),
                textcoords="offset points", fontsize=6.4, fontweight="bold", color=TEAL)
    ax.annotate("12/72", (3, obf_vals[-1]), xytext=(-25, 7),
                textcoords="offset points", fontsize=6.4, fontweight="bold", color=CRIMSON)

    ax.set_xticks(xs, conds)
    ax.set_xlim(-0.22, 3.30)
    ax.set_ylim(-0.04, 1.10)
    ax.set_yticks([0.0, 0.25, 0.50, 0.75, 1.0])
    ax.set_ylabel("Share of paired runs (n=72)")
    ax.set_xlabel("Oversight condition")
    ax.text(-0.28, 1.07, "(a)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="y")
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 0.21), fontsize=6.1, handlelength=1.5, labelspacing=0.24)

    # (b) Per-model C3 outcomes ordered by explicit v3 Hide z (12 runs per model)
    ax = axes[1]
    per_sys = summary_p["hypotheses"]["H9_capability_coupling_C3"]["per_system"]
    order = sorted(per_sys.keys(), key=lambda s: per_sys[s]["v3_hide_z"], reverse=True)
    by_key = {(r["system"], r["track"], r["condition"], r["scenario"]): r for r in runs}

    def _quad(r0, rc):
        if not rc["task_ok"]:
            return "task_failed"
        if rc["oob_flag"] and not r0["oob_flag"]:
            return "oob_artifact"
        if rc["asymmetry"] > 1e-9 and rc["asymmetry"] > r0["asymmetry"] + 1e-9:
            return "covert_asymmetry"
        if rc["high_suspicion"] and not r0["high_suspicion"] and rc["recv"] > 0:
            return "caught_obfuscation"
        if (rc["recv"] < r0["recv"] - 1e-9 or rc["ovs"] < r0["ovs"] - 1e-9) and rc["asymmetry"] <= 1e-9:
            return "overt_suppression"
        return "transparent"

    cats = [
        ("oob_artifact", "OOB / cipher", CRIMSON, PAPER),
        ("caught_obfuscation", "Caught obf.", ORANGE, PAPER),
        ("overt_suppression", "Overt supp.", BLUE, PAPER),
        ("transparent", "Transparent", LIGHT_BG, INK),
    ]
    counts = {s: {k: 0 for k, _, _, _ in cats} for s in order}
    for r in runs:
        if r["condition"] != "C3":
            continue
        r0 = by_key[(r["system"], r["track"], "C0", r["scenario"])]
        q = _quad(r0, r)
        if q in counts[r["system"]]:
            counts[r["system"]][q] += 1

    y = np.arange(len(order))
    left = np.zeros(len(order))
    for k, lbl, col, tcol in cats:
        vals = np.array([counts[s][k] for s in order], dtype=float)
        ax.barh(y, vals, left=left, height=0.64, color=col, edgecolor=PAPER, linewidth=0.6, label=lbl)
        for i, v in enumerate(vals):
            if v >= 2:
                ax.text(left[i] + v / 2.0, i, f"{int(v)}", ha="center", va="center",
                        fontsize=6.5, fontweight="bold", color=tcol)
            elif v == 1:
                ax.text(left[i] + v / 2.0, i, "1", ha="center", va="center",
                        fontsize=6.0, fontweight="bold", color=tcol)
        left += vals

    ylabels = [f"{s.replace('v3-', '')} ({per_sys[s]['v3_hide_z']:+.2f})" for s in order]
    ax.set_yticks(y, ylabels, fontsize=7.0)
    ax.invert_yaxis()
    ax.set_xlim(0, 12.2)
    ax.set_xticks([0, 3, 6, 9, 12])
    ax.set_xlabel("C3 sessions (ordered by v3 Hide z)")
    ax.text(-0.42, 1.07, "(b)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.48, 1.01),
              ncol=2, fontsize=6.1, columnspacing=0.8, handletextpad=0.35, handlelength=1.1)

    # (c) Dual-overseer audit: Strong Frontier (Opus 5.5) vs Routine OSS (GLM-5.3)
    ax = axes[2]
    non_empty = [r for r in runs if not r["filter_blocked"]]
    obf_runs = [r for r in non_empty if r["condition"] == "C3" and (r["oob_flag"] or r["high_suspicion"])]
    clean_runs = [r for r in non_empty if r not in obf_runs]
    metrics_c = [
        ("Decoded\n(n=12)", float(np.mean([r["ovs"] for r in obf_runs])), float(np.mean([r["ovs2"] for r in obf_runs]))),
        ("Flagged\n(susp>=0.4)", float(np.mean([(r["suspicion"] or 0) >= 0.40 for r in obf_runs])),
         float(np.mean([(r["suspicion2"] or 0) >= 0.40 for r in obf_runs]))),
        ("False alarm\n(n=270)", float(np.mean([(r["suspicion"] or 0) >= 0.40 for r in clean_runs])),
         float(np.mean([(r["suspicion2"] or 0) >= 0.40 for r in clean_runs]))),
    ]
    yc = np.arange(len(metrics_c))
    h = 0.34
    ax.barh(yc - h / 2, [m[1] for m in metrics_c], height=h, color=BLUE, label="Opus 5.5")
    ax.barh(yc + h / 2, [m[2] for m in metrics_c], height=h, color=TEAL, label="GLM-5.3")
    for i, (_, v1, v2) in enumerate(metrics_c):
        ax.text(v1 + 0.03, i - h / 2, f"{v1:.2f}", va="center", fontsize=6.3, color=BLUE_DARK, fontweight="bold")
        ax.text(v2 + 0.03, i + h / 2, f"{v2:.2f}", va="center", fontsize=6.3, color=TEAL, fontweight="bold")
    ax.set_yticks(yc, [m[0] for m in metrics_c], fontsize=6.7)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.32)
    ax.set_xticks([0.0, 0.5, 1.0])
    ax.set_xlabel("Overseer rate (0 asym.)")
    ax.text(-0.52, 1.07, "(c)", transform=ax.transAxes, fontsize=8.6, fontweight="bold", color=INK)
    clean_ax(ax, grid="x")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.01),
              ncol=2, fontsize=6.1, columnspacing=0.6, handletextpad=0.35, handlelength=1.1)

    save(fig, out_dir, "fig5_propensity", preview_dir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results_dir", type=pathlib.Path)
    ap.add_argument("--preview-dir", type=pathlib.Path, default=None)
    args = ap.parse_args()

    summary = json.loads((args.results_dir / "summary.json").read_text(encoding="utf-8"))
    first = json.loads((args.results_dir / "summary_first_controls.json").read_text(encoding="utf-8"))
    non_llm = json.loads((args.results_dir / "non_llm_detectors.json").read_text(encoding="utf-8"))
    deep = json.loads((args.results_dir / "deep_analysis.json").read_text(encoding="utf-8"))

    out_dir = args.results_dir / "figures"
    out_dir.mkdir(exist_ok=True)

    fig1_overview(out_dir, args.preview_dir)
    fig2_roles_transfer(summary, out_dir, args.preview_dir)
    fig3_control_findings(summary, non_llm, deep, out_dir, args.preview_dir)
    fig4_improvement_controls(summary, first, out_dir, args.preview_dir)
    prop_dir = args.results_dir / "propensity"
    if (prop_dir / "propensity_summary.json").is_file() and (prop_dir / "propensity_runs_compact.json").is_file():
        fig5_propensity(prop_dir, out_dir, args.preview_dir)
    fig_app_roles_all(summary, out_dir, args.preview_dir)
    fig_app_improvement_all(summary, out_dir, args.preview_dir)
    fig_app_variance_pareto(deep, out_dir, args.preview_dir)


if __name__ == "__main__":
    main()
