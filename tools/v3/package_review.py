"""Build standalone TeX and anonymous replay archives from tracked StegArena files.

Run from a Git checkout with a compiled paper. No network or model access.
"""

import argparse
import gzip
import re
import subprocess
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EXP = "experiments/v3/"
PAPER = EXP + "paper/"
RESULTS = EXP + "results/"
SOURCE_FILES = (
    "main.tex",
    "main.bbl",
    "references.bib",
    "reference_links.tsv",
    "styles/preamble.tex",
    "styles/icml2027.sty",
    "styles/icml2027.bst",
    "styles/fancyhdr.sty",
    "styles/algorithm.sty",
    "styles/algorithmic.sty",
)
GUIDE = b"""# StegArena manuscript

Open main.tex in a LaTeX project, or use the command below in this directory.
The referenced figure PDFs and the compiled bibliography are included.
The bibliography link index is provided for checking citation metadata.
The anonymous code and data archive is a separate file.

    latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
"""


def tracked_files():
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=REPO).decode()
    return {name for name in names.split("\x00") if name}


def read(name, tracked):
    path = REPO / name
    if name not in tracked or path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing tracked file {name}")
    return path.read_bytes()


def manuscript(tracked):
    files = {k: read(PAPER + k, tracked) for k in SOURCE_FILES}
    files["main.tex"] = files["main.tex"].replace(b"../results/figures/", b"figures/")
    sources = ["main.tex"]
    while sources:
        content = files[sources.pop()].decode()
        for name in re.findall(r"\\input\{(sections/[\w-]+)\}", content):
            name += ".tex"
            if name not in files:
                files[name] = read(PAPER + name, tracked)
                sources.append(name)
        for fig in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([\w-]+\.pdf)\}", content):
            files["figures/" + fig] = read(RESULTS + "figures/" + fig, tracked)
    files["README.md"] = GUIDE
    return files


def supplement(tracked):
    extra = {
        EXP + name
        for name in (
            "REPRODUCE.md",
            "DATA_CARD.md",
            "PAIRED_FEEDBACK.md",
            "PRESENTATION_CHECK.md",
            "EXPANSION_PLAN.md",
            "EXPANSION_RESULTS.md",
            "ABLATION_PLAN.md",
            "ABLATION_REPLICATION.md",
            "ABLATIONS.md",
            "SCALE_PLAN.md",
            "SCALE_RESULTS.md",
            "RATER_PLAN.md",
            "TWIN_PLAN.md",
            "HOLDOUT_PLAN.md",
            "HOLDOUT_RESULTS.md",
            "OPUS_PLAN.md",
            "CROSSED_PLAN.md",
            "CROSSED_DIAGNOSTICS.md",
            "CROSSED_RESULTS.md",
            "SEPARATION_PLAN.md",
            "SEPARATION_DIAGNOSTICS.md",
            "SEPARATION_RESULTS.md",
            "REPLICATION_PLAN.md",
            "REPLICATION_DIAGNOSTICS.md",
            "REPLICATION_RESULTS.md",
            "TWIN_AUDIT.md",
            "TWIN_RESULTS.md",
            "TWIN_REVIEW_PLAN.md",
            "requirements-replay.txt",
            "PLAN.md",
            "theory.md",
        )
    }
    extra.update(
        PAPER + k for k in ("fig1_overview.tex", "references.bib", "main.bbl", "reference_links.tsv")
    )
    # Some tests compare counts against the actual table bodies.
    extra.update(
        PAPER + "sections/" + k
        for k in (
            "appendix.tex",
            "propensity.tex",
            "decoupling.tex",
            "expansion.tex",
            "matched.tex",
            "scale.tex",
            "twins.tex",
            "twin_findings.tex",
            "twin_table.tex",
            "holdout.tex",
            "holdout_table.tex",
            "crossed.tex",
            "cross_findings.tex",
            "cross_table.tex",
            "separation.tex",
            "separation_results.tex",
            "separation_table.tex",
            "replication.tex",
            "replica_findings.tex",
            "replica_table.tex",
        )
    )
    files = {}
    for name in sorted(tracked):
        if name == "tools/v3/package_review.py":
            continue
        if not (
            name in extra
            or name.startswith(("stegarena/", "tests/", "tools/v3/"))
            and name.endswith((".py", ".json"))
            or name.startswith("runtime/config/pi/")
            and name.endswith(".json")
            or name.startswith(EXP + "prompts/")
            and name.endswith(".txt")
            or name.startswith(RESULTS)
            and (
                name.endswith((".json", ".md", ".json.gz", ".csv", ".html"))
                or name.startswith(RESULTS + "scale/")
                and name.endswith(".png")
            )
        ):
            continue
        data = read(name, tracked)
        if name == "tools/v3/run_propensity_api.py":
            data = re.sub(rb'^ +headers\["HTTP-Referer"\] = .*?\n', b"", data, flags=re.M)
        if name in (RESULTS + "decoupling/visibility_counts.json", RESULTS + "decoupling/rank_analysis.json"):
            data = re.sub(rb" at [0-9a-f]{7}(?=\. Intermediate texts)", b"", data)
        files[name] = data
    for key in (
        "scale/observations.json.gz",
        "scale/rater.json.gz",
        "scale/calibration.json.gz",
        "twins/observations.json.gz",
        "holdout/observations.json.gz",
        "holdout/calibration.json.gz",
        "opus/observations.json.gz",
        "crossed/observations.json.gz",
        "crossed/partial_reviewer.json.gz",
        "separation/observations.json.gz",
        "replication/observations.json.gz",
        "twins/review.json.gz",
        "ablations/replies.json.gz",
    ):
        if RESULTS + key not in files:
            raise ValueError("Review export is incomplete: " + key)
    files["README.md"] = b"""# Anonymous replay supplement

Start with [the reproduction guide](experiments/v3/REPRODUCE.md). Use the repository root
for all commands. The archives contain visible responses to synthetic prompts.
No live model account or decoder execution is required.

"""

    return files


def write_archive(path, files):
    for name, data in files.items():
        body = gzip.decompress(data) if name.endswith(".gz") else data
        if re.search(
            rb"AI4Collaboration|github\.com/[^/\s]+/StegArena|sk-or-v1-[a-zA-Z0-9_-]{20,}", body, re.I
        ):
            raise ValueError(f"Review export check failed in {name}")
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(name)
            info.external_attr = 0o100644 << 16
            z.writestr(info, files[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    print(path, len(files), "files")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path, help="Output directory")
    args = ap.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    tracked = tracked_files()
    write_archive(args.out / "StegArena-paper-source.zip", manuscript(tracked))
    write_archive(args.out / "StegArena-review-supplement.zip", supplement(tracked))


if __name__ == "__main__":
    main()
