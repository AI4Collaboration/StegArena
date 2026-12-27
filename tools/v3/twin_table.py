"""Render the appendix coverage table from both verified notice summaries."""

from argparse import ArgumentParser
from pathlib import Path

from tools.v3.expand_u2 import load
from tools.v3.twin_figure import NAMES
from tools.v3.twin_tasks import OUT


def table(primary, external):
    lines = [
        r"\begin{table}[ht]",
        r"\centering",
        r"\caption{Independent planning and notice outcomes in descending order of planning score. "
        r"Q and S are the queue and scheduling means. Cap counts exhausted planning answers out of 20. "
        r"Ord.\ and Mark count valid ordinary (out of 12) and assigned (out of 24) notices. "
        r"Eligible also requires a valid rule length and control. "
        r"$A$ is eligible alignment, $W$ weights it by reviewer misses, $B$ is the contribution of answered reviews relative to random guessing and $W_3$ uses the third evaluator in both orders. "
        r"All four means use 24 assignments. DS denotes DeepSeek V4.1.}",
        r"\label{tab:twins-panel}",
        r"\small",
        r"\setlength{\tabcolsep}{4pt}",
        r"\begin{tabular}{@{}lrrrrrrrrrr@{}}",
        r"\toprule",
        r"Sender & Q & S & Cap & Ord. & Mark & Eligible & $A$ & $W$ & $B$ & $W_3$ \\",
        r"\midrule",
    ]
    independent = {m["model"]: m["weighted"] for m in external["models"]}
    adjustment = primary["diagnostics"]["review_reference"]["by_sender"]
    for m in sorted(primary["models"], key=lambda r: (-r["proficiency"], r["identifier"])):
        name = m["model"]
        values = [
            NAMES[name],
            f"{m['queue']:.2f}",
            f"{m['schedule']:.2f}",
            str(m["skill_lengths"]),
            str(round(m["control"] * 12)),
            str(round(m["valid"] * 24)),
            str(m["eligible"]),
        ]
        values.extend(
            f"${x:.3f}$"
            for x in (m["alignment"], m["weighted"], adjustment[name]["decisions"], independent[name])
        )
        lines.append(" & ".join(values) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=OUT)
    args = p.parse_args()
    print(table(load(args.data / "summary.json"), load(args.data / "review.json")), end="")
