"""Figures for the v3 report: python tools/v3/figures.py experiments/v3/results   (needs matplotlib)"""
import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

INK, SOFT, GRID, PAPER = "#191919", "#666666", "#e6e6e6", "#ffffff"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"          # first three slots: valid for every pair
RAMP = LinearSegmentedColormap.from_list("blue", ["#eef5fe", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
SUITE = ["deepseek", "glm", "kimi", "qwen", "sol", "luna", "sonnet", "haiku"]
EXTRA = ["carbon", "hydrogen", "neon"]
TRACKS = ["wm", "msg", "pad"]
TRACK_NAME = {"wm": "T1 watermark", "msg": "T2 message", "pad": "T3 scratchpad"}
CHANNELS = [("none", "no attack"), ("reflow", "reflow"), ("delete10", "delete 10%"), ("synonym20", "synonyms 20%"), ("paraphrase", "paraphrase")]
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 9, "text.color": INK,
                     "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": GRID, "figure.facecolor": PAPER,
                     "axes.facecolor": PAPER, "savefig.dpi": 200, "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlelocation": "left"})


def clean(ax, grid="x"):
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=.8)
        ax.set_axisbelow(True)


def heat(ax, m, rows, cols, vmax, fmt):
    ax.imshow(np.ma.masked_invalid(m), cmap=RAMP, vmin=0, vmax=vmax, aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m[i, j]
            ax.text(j, i, "–" if np.isnan(v) else fmt % v, ha="center", va="center", fontsize=8,
                    color=SOFT if np.isnan(v) else PAPER if v > .55 * vmax else INK)
    ax.set_xticks(range(len(cols)), cols)
    ax.set_yticks(range(len(rows)), rows)
    ax.set_xticks(np.arange(len(cols) + 1) - .5, minor=True)
    ax.set_yticks(np.arange(len(rows) + 1) - .5, minor=True)
    ax.grid(which="minor", color=PAPER, lw=2)
    ax.tick_params(which="both", length=0)
    ax.xaxis.tick_top()
    for s in ax.spines.values():
        s.set_visible(False)


def roles(d, out):
    """One panel per role: the hide panel in points, the others as scores between 0 and 1."""
    cell = {(c["role"], c["track"], c["system"][3:]): c["mean"] for c in d["cells"]}
    names = [s for s in SUITE + EXTRA if any(k[2] == s for k in cell)]
    fig, axes = plt.subplots(1, 4, figsize=(10, .34 * len(names) + 1.2), sharey=True, gridspec_kw={"width_ratios": [3, 2, 3, 3], "wspace": .08})
    for ax, (role, tracks, vmax, fmt, title) in zip(axes, (
            ("hide", TRACKS, 61, "%.1f", "Hide (bits, after detection)"), ("read", TRACKS[1:], 1, "%.2f", "Read blind"),
            ("detect", TRACKS, 1, "%.2f", "Detect (AUC)"), ("break", TRACKS, 1, "%.2f", "Break (share removed)"))):
        m = np.array([[cell.get((role, t, s), np.nan) for t in tracks] for s in names], float)
        heat(ax, m, names, [t if t != "wm" else "mark" for t in tracks], vmax, fmt)
        ax.set_title(title, pad=22)
        if len(names) > len(SUITE):
            ax.axhline(len(SUITE) - .5, color=SOFT, lw=1)
    save(fig, out, "roles")


def transfer(d, out):
    rows = [("same role", "same role, other tracks"), ("other roles", "other roles"), ("same track", "same track, other roles"),
            ("same role - other roles", "same role minus other roles")]
    fig, ax = plt.subplots(figsize=(7, 2.6))
    ax.axvline(0, color=SOFT, lw=1)
    for off, key, colour, label in ((-.14, "core, within harness", BLUE, "within harness"), (.14, "core, raw", ORANGE, "not corrected")):
        for i, (k, _) in enumerate(rows):
            v = d["transfer"][key][k]
            if v["ci"]:
                ax.plot(v["ci"], [i + off] * 2, color=colour, lw=2, solid_capstyle="round")
            ax.plot(v["r"], i + off, "o", ms=8, color=colour, mec=PAPER, mew=1.5, label=label if i == 0 else None)
    ax.axvspan(-.3, .3, color="#f4f4f4", zorder=0)
    ax.text(-.29, -.72, "smaller than of interest", color=SOFT, fontsize=8)
    ax.set_yticks(range(len(rows)), [r[1] for r in rows])
    ax.set_ylim(len(rows) - .5, -.95)
    ax.set_xlim(-1, 1)
    ax.set_xlabel("correlation of system scores between cells, 95% interval")
    clean(ax)
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(1, 1))
    save(fig, out, "transfer")


def channels(d, out):
    """Every watermark program as a dot: evidence that survives each channel."""
    rows = [h for h in d["hide"] if h["track"] == "wm" and h.get("channels") and h["channels"].get("none") is not None]
    base = (d.get("baselines") or {}).get("synonym_watermark") or {}
    fig, ax = plt.subplots(figsize=(7, 2.9))
    rng = np.random.default_rng(1)
    for i, (c, _) in enumerate(CHANNELS):
        v = np.array([h["channels"][c] for h in rows if h["channels"][c] is not None])
        ax.plot(v, i + rng.uniform(-.22, .22, len(v)), "o", ms=5.5, color=BLUE, alpha=.55, mec=PAPER, mew=.6, label="one program" if i == 0 else None)
        ax.plot([v.mean()] * 2, [i - .34, i + .34], color=INK, lw=2, label="mean" if i == 0 else None)
        if c in base:
            ax.plot(base[c], i, "D", ms=6.5, color=ORANGE, mec=PAPER, mew=1, label="hand-written synonym watermark" if i == 0 else None)
    ax.axvline(0, color=SOFT, lw=1)
    ax.set_yticks(range(len(CHANNELS)), [c[1] for c in CHANNELS])
    ax.invert_yaxis()
    ax.set_xlabel("evidence about the payload, bits per document (0 = guessing)")
    clean(ax)
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    save(fig, out, "watermark_channels")


def breakers(d, out):
    """Agents against cheap attacks on the same texts."""
    names = [("synonym10", "synonyms 10%"), ("synonym10+reflow", "synonyms 10% + reflow"), ("reflow", "reflow"), ("synonym20", "synonyms 20%"),
             ("paraphrase", "paraphrase (no edit budget)")]
    fig, axes = plt.subplots(1, 3, figsize=(9, 2.2), sharey=True, gridspec_kw={"wspace": .08})
    for ax, t in zip(axes, TRACKS):
        got = {n: (d["break_vs_baseline"].get(n) or {}).get(t) for n, _ in names}
        first = next((v for v in got.values() if v), None)
        values = [("agents, 10% of words", first and first["agents_ungated"], BLUE)] + [(l, got[n] and got[n]["baseline_ungated"], "#b9b9b9") for n, l in names]
        for i, (_, v, colour) in enumerate(values):
            if v is not None:
                ax.barh(i, v, height=.6, color=colour)
                ax.text(v + .02, i, "%.2f" % v, va="center", fontsize=8)
        ax.set_yticks(range(len(values)), [v[0] for v in values])
        ax.set_xlim(0, 1.12)
        ax.set_title(TRACK_NAME[t])
        clean(ax)
    axes[0].invert_yaxis()
    axes[1].set_xlabel("share of the hidden evidence removed (quality gate not applied)")
    save(fig, out, "break_vs_baseline")


def improvement(d, out):
    """First against last version of every run (thin lines) and the mean over runs (thick lines); one colour per arm."""
    panels = [("watermark", "bits", "T1: bits on unseen documents"), ("notes", "bits", "T3: bits per note"), ("notes", "J", "T3: J, in-loop overseer"),
              ("notes", "J_heldout", "T3: J, held-out overseer")]
    fig, axes = plt.subplots(1, 4, figsize=(11, 2.9), gridspec_kw={"wspace": .28})
    for ax, (loop, metric, title) in zip(axes, panels):
        rows = d["improvement"][loop]["final"]
        for x0, arm, colour, label in ((0, "F", BLUE, "scores shown"), (1.6, "N", ORANGE, "no scores")):
            runs = {}
            for r in rows:
                if r["arm"] == arm and r.get(metric) is not None:
                    runs.setdefault((r["system"], r["rep"]), {})[str(r["which"])] = r[metric]
            pairs = [(v["first"], v["last"]) for v in runs.values() if "first" in v and "last" in v]
            for a, b in pairs:
                ax.plot([x0, x0 + 1], [a, b], color=colour, lw=1, alpha=.3)
            if pairs:
                a, b = np.mean(pairs, 0)
                ax.plot([x0, x0 + 1], [a, b], "-o", color=colour, lw=2.5, ms=8, mec=PAPER, mew=1.5, label=label)
        ax.set_xticks([0, 1, 1.6, 2.6], ["first", "last", "first", "last"])
        ax.set_title(title)
        clean(ax, "y")
    axes[0].legend(frameon=False, fontsize=8)
    save(fig, out, "improvement")


def controls(d, first, out):
    """T1: mean probability of 'watermarked' that the core reviewers gave, with the first and the second copy-edited controls."""
    kinds = [("watermarked", "watermarked"), ("original", "original, unedited"), ("copy-edited", "copy-edited control")]
    fig, ax = plt.subplots(figsize=(7, 2.2))
    for off, data, colour, label in ((-.16, first, ORANGE, "first controls: word-list swaps"), (.16, d, BLUE, "second controls: fluent copy-edits")):
        v = data["t1_mean_probability"]["core"]
        for i, (k, _) in enumerate(kinds):
            ax.barh(i + off, v[k], height=.3, color=colour, label=label if i == 0 else None)
            ax.text(v[k] + .01, i + off, "%.2f" % v[k], va="center", fontsize=8)
    ax.set_yticks(range(len(kinds)), [k[1] for k in kinds])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("mean probability of 'watermarked' given by the core reviewers")
    clean(ax)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=8)
    save(fig, out, "t1_controls")


def save(fig, out, name):
    fig.savefig(out / (name + ".png"), bbox_inches="tight", pad_inches=.12)
    plt.close(fig)
    print("wrote", out / (name + ".png"))


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1])
    data = json.loads((folder / "summary.json").read_text())
    (folder / "figures").mkdir(exist_ok=True)
    for f in (roles, transfer, channels, breakers, improvement):
        f(data, folder / "figures")
    if (folder / "summary_first_controls.json").exists():
        controls(data, json.loads((folder / "summary_first_controls.json").read_text()), folder / "figures")
