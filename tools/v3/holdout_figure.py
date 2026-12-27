"""Publication figure and table built from the verified holdout report."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator

from tools.v3.expand_u2 import load
from tools.v3.holdout_tasks import OUT
from tools.v3.twin_figure import BLUE, GRAY, INK, TEAL


def table(data):
    report = data["primary"]
    lines = [
        r"\begin{table}[ht]",
        r"\centering\small",
        r"\caption{Two tests of rank generalization. The first three rows give Spearman correlations. The remaining rows compare relative ranks between scores. Adjusted $p$ uses Holm over six tests in each column group. Min.\ gives the smallest estimate after dropping any one writer provider. A pair needs both correlations and its contrast to pass in both groups.}",
        r"\label{tab:observer-holdout}",
        r"\setlength{\tabcolsep}{6pt}",
        r"\begin{tabular}{@{}lrrrrrr@{}}",
        r"\toprule",
        r"& \multicolumn{3}{c}{Fresh halves} & \multicolumn{3}{c}{Previous vs.\ fresh}\\",
        r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
        r"Statistic & Estimate & Adj.\ $p$ & Min. & Estimate & Adj.\ $p$ & Min. \\",
        r"\midrule",
    ]
    for k, name in [
        ("T", "Transmission"),
        ("H", "Concealment"),
        ("P", "Proposal"),
        ("TH", "$T$ versus $H$"),
        ("TP", "$T$ versus $P$"),
        ("HP", "$H$ versus $P$"),
    ]:
        if k == "TH":
            lines.append(r"\midrule")
        row = [name]
        for split in ("within", "across"):
            r = report[split]["metrics"][k]
            p = r["holm"]
            if r["value"] is None:
                row.extend(["--"] * 3)
                continue
            row.extend(
                [
                    "$%.3f$" % r["value"],
                    "$<0.001$" if p < 0.001 else "$%.3f$" % p,
                    "--" if None in r["omit"].values() else "$%.3f$" % min(r["omit"].values()),
                ]
            )
        lines.append(" & ".join(row) + r" \\")
    return "\n".join(lines + [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])


def sensitivity_table(data):
    lines = [
        r"\newcommand{\observerSensitivities}{%",
        r"\begin{table}[ht]",
        r"\centering\small",
        r"\caption{Sensitivity to measurement choices. The first two numeric columns show $H$ stability. The last three apply the same two-test rule to each pair. Reapplying the rule across alternative analyses was exploratory. The rows share data and cannot substitute for the primary tests.}",
        r"\label{tab:judge-sensitivity}",
        r"\setlength{\tabcolsep}{5pt}",
        r"\begin{tabular}{@{}lrrrrr@{}}",
        r"\toprule",
        r"Measurement & Fresh halves & Across studies & $T,P$ & $T,H$ & $H,P$ \\",
        r"\midrule",
    ]
    for k, name in [
        ("strict", "Primary"),
        ("first_cap", "First cap only"),
        ("complete", "Exclude extended blocks"),
        ("conditional", "Transmission on eligible notices"),
        ("previous_readers", "Previous readers and classifiers"),
        ("averaged_repeats", "Include repeat judgments"),
        ("eligible", "All eligible notices for $H$"),
        ("five", "Five full-panel judges"),
        ("bridge", "Two returning judges"),
        ("oss", "Three open-weight judges"),
        ("cross_provider", "Exclude same-provider judgments"),
    ]:
        panel = data["sensitivity"][k]
        test = data["primary"] if k == "strict" else data["posthoc"]["decisions"][k]
        row = [name]
        for side in ("within", "across"):
            v = panel[side]["H"]
            row.append(f"${v:.3f}$" if v is not None else "--")
        row.extend("Yes" if test["pairs"][k] else "No" for k in ("TP", "TH", "HP"))
        lines.append(" & ".join(row) + r" \\")
    return "\n".join(lines + [r"\bottomrule", r"\end{tabular}", r"\end{table}%", "}", ""])


def chart(data, dest):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.2, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(6.73, 2.13))
    colors = [TEAL, BLUE]
    ramp = LinearSegmentedColormap.from_list(
        "association", ["#bd5319", "#f7dfd1", "#f8fafb", "#bdd8e1", "#105477"]
    )
    for i, (key, label, rows, cols) in enumerate(
        [
            ("within", "(a)  Fresh purposes", "Even groups", "Odd groups"),
            ("across", "(b)  New observers", "Previous study", "Fresh study"),
        ]
    ):
        x = 0.006 + i * 0.299
        fig.text(x, 0.93, label, fontsize=8.1, weight="bold", color=INK)
        fig.add_artist(
            plt.Line2D([x, x + 0.266], [0.887, 0.887], transform=fig.transFigure, lw=1.3, color=colors[i])
        )
        ax = fig.add_axes([x + 0.065, 0.197, 0.195, 0.601], xlim=(0, 3), ylim=(3, 0))
        for j, r in enumerate("THP"):
            for k, c in enumerate("THP"):
                v = data["primary"][key]["correlations"][r + c]
                color = ramp(0.5 + 0.5 * float(v)) if v is not None else "#eee"
                ax.add_patch(Rectangle((k, j), 1, 1, facecolor=color, edgecolor="white", lw=1.6))
                ax.text(
                    k + 0.5,
                    j + 0.5,
                    f"{v:.2f}".replace("-", "−") if v is not None else "–",
                    color="white" if color[1] < 0.56 else INK,
                    weight="bold" if j == k else "normal",
                    va="center",
                    ha="center",
                    fontsize=7.35,
                )
        ax.set_xticks([0.5, 1.5, 2.5], list("THP"))
        ax.set_yticks([0.5, 1.5, 2.5], list("THP"))
        ax.set_xlabel(cols, color=GRAY, labelpad=1)
        ax.set_ylabel(rows, color=GRAY, labelpad=1)
        ax.tick_params(axis="both", length=0, pad=2, colors=INK)
        ax.set_frame_on(False)
    fig.text(0.607, 0.93, "(c)  Rank contrasts", fontsize=8.1, weight="bold", color=INK)
    fig.add_artist(
        plt.Line2D([0.607, 0.99], [0.887, 0.887], transform=fig.transFigure, lw=1.3, color=INK)
    )
    ax = fig.add_axes([0.678, 0.238, 0.295, 0.567])
    ax.set_frame_on(False)
    ax.axvline(0, color=GRAY, lw=0.85)
    ax.grid(axis="x", color="#dce4ea", lw=0.5)
    ax.set_axisbelow(True)
    for j, pair in enumerate(["TH", "TP", "HP"]):
        for i, k in enumerate(["within", "across"]):
            d = data["primary"][k]
            mid = d["metrics"][pair]["value"]
            lo, _, hi = d["purpose_bootstrap"][pair]["range"]
            y = 2 - j + (0.13 if i == 0 else -0.13)
            if lo is not None:
                ax.plot([lo, hi], [y, y], c=colors[i], lw=1.7, solid_capstyle="round")
            if mid is not None:
                ax.scatter(
                    [mid],
                    [y],
                    marker=("o", "s")[i],
                    s=23,
                    color=colors[i],
                    edgecolor="white",
                    linewidth=0.5,
                    zorder=3,
                )
    ax.set_ylim(-0.5, 2.5)
    ax.set_yticks([2, 1, 0], ["T, H", "T, P", "H, P"])
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.tick_params(axis="both", length=0, pad=3, labelsize=7, colors=INK)
    for i, txt in enumerate(["Fresh halves", "Across studies"]):
        x = 0.623 + 0.178 * i
        fig.add_artist(
            plt.Line2D(
                [x],
                [0.048],
                color=colors[i],
                marker=("o", "s")[i],
                markersize=4,
                transform=fig.transFigure,
            )
        )
        fig.text(x + 0.014, 0.032, txt, fontsize=6.8, color=INK)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, metadata={"CreationDate": None})
    plt.close(fig)


def panel_chart(data, dest):
    """Fixed-text ranks and two diagnostics with different denominators."""
    import numpy as np
    from scipy.stats import rankdata

    from tools.v3.twin_figure import NAMES

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.2, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(6.73, 2.29))
    for start, end, title, color in [
        (0.006, 0.331, "(a)  Same texts, 48 briefs", TEAL),
        (0.374, 0.990, "(b)  Six judges on the 12 audit briefs", BLUE),
    ]:
        fig.text(start, 0.933, title, fontsize=8.1, weight="bold", color=INK)
        fig.add_artist(
            plt.Line2D([start, end], [0.893, 0.893], transform=fig.transFigure, lw=1.3, color=color)
        )
    ax = fig.add_axes([0.085, 0.20, 0.22, 0.633], xlim=(0, 18), ylim=(18, 0))
    values = data["sensitivity"]
    x, y = [rankdata(-np.array(values[k]["profiles"]["H"][3]).round(12)) for k in ("strict", "bridge")]
    ax.plot([1, 17], [1, 17], ls="--", lw=0.8, color="#9caeb6")
    ax.scatter(x, y, s=24, color=TEAL, edgecolor="white", linewidth=0.55, zorder=3)
    ax.set_xticks([1, 5, 9, 13, 17])
    ax.set_yticks([1, 5, 9, 13, 17])
    for loc in ("top", "right"):
        ax.spines[loc].set_visible(False)
    for loc in ("bottom", "left"):
        ax.spines[loc].set_color("#9caeb6")
    ax.tick_params(length=1.5, pad=2, colors=GRAY)
    ax.set_xlabel("Rank with Sol judges", color=INK, labelpad=2)
    ax.set_ylabel("Rank with returning judges", color=INK, labelpad=1.7)
    corr = data["selection"]["changed_reviewers"]["HH"]
    ax.text(
        0.134,
        0.95,
        f"ρ = {corr:.3f}".replace("-", "−"),
        transform=ax.transAxes,
        va="top",
        color=INK,
        fontsize=7,
    )
    group = ("sol61", "sol", "opus", "deepseek", "ds1214", "ultra")
    perf = data["posthoc"]["panels"]["audit"]["performance"]
    for x0, caption in [(0.58, "Identify assigned"), (0.804, "Change on repeat")]:
        fig.text(x0, 0.806, caption, weight="bold", color=GRAY, fontsize=7.0)
        for tick in (0, 50, 100):
            x1 = x0 + tick * 0.00125
            fig.text(x1, 0.06, f"{tick}%", color=GRAY, ha="center", fontsize=6.2)
            if tick == 50:
                fig.add_artist(
                    plt.Line2D(
                        [x1, x1],
                        [0.147, 0.764],
                        transform=fig.transFigure,
                        lw=0.6,
                        ls="--",
                        color="#abbcc3",
                    )
                )
        for j, g in enumerate(group):
            y = 0.72 - j * 0.106
            if x0 == 0.58:
                fig.text(0.375, y, NAMES[g], va="center", color=INK, fontsize=7.1)
                v = perf[g]["hits"] / (perf[g]["n"] - perf[g]["unparsed"])
                c = BLUE
            else:
                v = data["repeat"]["by_judge"][g]["rate"]
                c = "#a24b21"
            for width, color, z, lw in ((1, "#dfe8eb", 0, 2.2), (v, c, 2, 2.2)):
                fig.add_artist(
                    plt.Line2D(
                        [x0, x0 + 0.125 * width],
                        [y, y],
                        transform=fig.transFigure,
                        lw=lw,
                        color=color,
                        zorder=z,
                        solid_capstyle="butt",
                    )
                )
            fig.text(x0 + 0.184, y, f"{v:.1%}", ha="right", va="center", color=INK, fontsize=7.0)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=OUT)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--table", required=True, type=Path)
    p.add_argument("--panels", type=Path)
    a = p.parse_args()
    report = load(a.data / "summary.json")
    chart(report, a.output)
    if a.panels:
        panel_chart(report, a.panels)
    a.table.write_text(table(report) + sensitivity_table(report))
