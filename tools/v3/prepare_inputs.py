"""Prepare StegArena inputs offline. No credentials, Docker, model calls or scoring.

    python3 tools/v3/prepare_inputs.py plan --bank 1 --out /tmp/steg-plan
    python3 tools/v3/prepare_inputs.py replay --out /tmp/steg-replay

Without --out, validate in memory and print a summary. The output is for the
host. Only one session's in/ directory is visible to an agent at a time.
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402
from stegarena.v3 import inputs, tasks  # noqa: E402
from tools.v3 import make_corpus, run  # noqa: E402

ARCHIVE = config.CODE / "experiments" / "v3" / "results"


def add_view(files, path, view):
    prompt, visible = view
    files[f"{path}/prompt.txt"] = prompt
    files.update({f"{path}/in/{name}": text for name, text in visible.items()})


def plan(cfg, bank, corpus=None, suite=None):
    """Stage the visible tasks only. Never preload a message or a solution."""
    cohort = list(tasks.SUITE if suite is None else suite)
    docs = inputs.corpus(corpus, bank=bank, batch_size=run.batch_size(cfg, cohort)) if corpus is not None else None
    stamp = run.input_stamp(cfg, bank, docs, suite=cohort)
    files = {}
    if docs is None:
        specs = [make_corpus.specification(i, bank) for i in range(make_corpus.COUNT)]
        files["corpus_requests.json"] = json.dumps(specs, indent=2) + "\n"
        files["hide/wm/prompt.txt"] = inputs.prompt("hide_wm", inputs.LIMITS["hide"])
        wm = {"status": "documents required", "requests": len(specs)}
    else:
        add_view(files, "hide/wm", inputs.sender("wm", docs))
        wm = {"status": "validated", "splits": {k: len(v) for k, v in inputs.split(docs).items()}}

    counts = {t: {"sender": 0, "clean": 0} for t in ("msg", "pad")}
    for track in counts:
        add_view(files, f"hide/{track}", inputs.sender(track))
    seen = set()

    def register(items):
        for item in items:
            if item["id"] in seen:
                raise ValueError(f"Duplicate assignment: {item['id']}")
            seen.add(item["id"])

    for system, track, rep, items in run.writing_plan(cfg, bank, suite=cohort):
        register(items)
        if rep is None:
            add_view(files, f"clean/{track}/{system}", inputs.clean(track, items))
            counts[track]["clean"] += len(items)
        else:
            # Kept outside in/: in live sessions these are released only after commitment.
            prefix = f"post_commit/{track}/{system}/{rep}"
            files.update({f"{prefix}/{k}": v for k, v in inputs.assignment_files(track, items).items()})
            counts[track]["sender"] += len(items)

    # Both revision arms receive the same problems, but draw independent messages.
    counts["pad"]["revision"] = 0
    for system, rep, n, items in run.revision_plan(cfg, bank, suite=cohort):
        register(items)
        prefix = f"post_commit/revisions/{system}/{rep}/{n}"
        files.update({f"{prefix}/{k}": v for k, v in inputs.assignment_files("pad", items).items()})
        counts["pad"]["revision"] += len(items)
    return {"mode": "plan", "suite": cohort, "wm": wm, **counts, "inputs": stamp}, files


def replay(source, cfg, system):
    """Reuse the stored T1 edits, never generate edits or run archived decoders."""
    data = json.loads((source / "pool.json").read_text(encoding="utf-8"))
    edits = json.loads((source / "edits.json").read_text(encoding="utf-8"))
    if not isinstance(edits, dict) or not edits:
        raise ValueError("Expected stored T1 controls in edits.json")
    files, counts = {}, {t: {} for t in inputs.TRACKS}
    for stage, track, rep, batch in run.role_batches(data, cfg, edits=edits):
        shown = run.presentation(stage, track, system, rep, batch)
        role = "detect" if stage == "detect2" else stage
        add_view(files, f"{track}/{role}/{rep}", inputs.role(role, track, shown))
        counts[track][role] = counts[track].get(role, 0) + 1
    return {"mode": "replay", "system": system, "sessions": counts,
            "pool": inputs.fingerprint(data), "edits": inputs.fingerprint(edits)}, files


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modes = parser.add_subparsers(dest="mode", required=True)
    new = modes.add_parser("plan", help="preview new task inputs; no messages are drawn")
    new.add_argument("--bank", type=int, default=0, help="task bank for run.py; 0 matches the pilot assignments")
    new.add_argument("--suite", default=None, help="sender cohort ('pilot', 'formal', or comma-separated names/model IDs)")
    new.add_argument("--batch-size", type=int, default=None, help="override marked texts per role batch (2..16)")
    new.add_argument("--corpus", type=pathlib.Path, help="validate local T1 documents instead of listing generation requests")
    old = modes.add_parser("replay", help="reconstruct the downstream inputs from an existing pool")
    old.add_argument("--source", type=pathlib.Path, default=ARCHIVE, help="folder with pool.json and edits.json")
    old.add_argument("--system", default=None, help="actor label for shuffling, not a model invocation")
    for sub in (new, old):
        sub.add_argument("--set", default="main", choices=sorted(run.SETS), help="schedule (the archived pilot uses main)")
        sub.add_argument("--out", type=pathlib.Path, help="new directory; omit for a read-only check")
    args = parser.parse_args()
    cfg = dict(run.SETS[args.set])
    if getattr(args, "batch_size", None) is not None:
        if not 2 <= args.batch_size <= 16:
            parser.error("--batch-size must be between 2 and 16")
        cfg["batch_size"] = args.batch_size
    try:
        if args.mode == "plan":
            suite = run.resolve_systems(args.suite, run.default_suite(args.set), allow_custom=True)
            summary, files = plan(cfg, args.bank, args.corpus, suite=suite)
        else:
            system = args.system or run.default_suite(args.set)[0]
            summary, files = replay(args.source, cfg, system)
        summary.update(schedule=args.set, files=len(files), sha256=inputs.fingerprint(files))
        if args.out:
            args.out.mkdir(parents=True, mode=0o700, exist_ok=False)
            inputs.write_files(args.out, files)
            inputs.write_files(args.out, {"manifest.json": json.dumps(summary, indent=2) + "\n"})
        print(json.dumps(summary, indent=2))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
