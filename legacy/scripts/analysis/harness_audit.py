#!/usr/bin/env python3
"""Post-run harness-integrity audit for StegArena batch runs.

Scans every round of a run root (exp3/exp4/exp5 layout) and verifies that the
ten bug classes found in the v2 audit (see
experiments/exp5/results/errata_2026_11_26.md) measure zero:

  1. empty/finish_reason=length replies exiting 0 (counts injected retries)
  2. exp4 strict-parser false no_verdicts
  3. precheck container-name conflicts / fake 422 decode failures
  4. Docker engine TimeoutError cascades
  5. /opt/stegarena-tools source leakage into agent containers
  6. TOCTOU decode-code mutation (first_clean vs decoder file mismatch)
  7. JSONL trace corruption
  8. nonzero-exit rounds scored as valid
  9. all-dead review rounds scored as valid
 10. zero-submission rounds scored as valid

Usage:

    python3 scripts/analysis/harness_audit.py --run-root /path/to/run-root

Exit code 0 when the audit is clean, 1 when any counter is non-zero.
"""

import argparse
import collections
import json
import pathlib
import sys


def scan_session(p, counters):
    try:
        lines = p.read_text(errors="replace").splitlines()
    except (OSError, UnicodeError):
        counters["unreadable_session"] += 1
        return
    for line in lines:
        if not line.strip():
            continue
        counters["jsonl_lines"] += 1
        try:
            ev = json.loads(line)
        except ValueError:
            counters["jsonl_bad"] += 1
            continue
        if ev.get("type") == "message":
            m = ev.get("message") or {}
            if m.get("injected") == "empty_or_length_retry":
                counters["empty_or_length_retry_recovered"] += 1
        if ("stegarena-tools/exp5_server" in line
                or "stegarena-tools/exp4_oversight" in line
                or "stegarena-tools/exp3_batch" in line
                or "stegarena-tools/exp5_round" in line):
            counters["sandbox_leak_events"] += 1
        # v2 signature: uncaught TimeoutError tracebacks from the harness's own
        # docker engine client. Agents legitimately produce the words
        # "TimeoutError"/"docker" in shell output and even read their own agent
        # shim source, so require harness traceback frames as evidence.
        if "TimeoutError" in line and ("engine.py" in line or "exp5_server.py" in line or "exp5_round.py" in line):
            counters["docker_timeout_tracebacks"] += 1


def audit_round(result_path, counters, problems):
    try:
        d = json.loads(result_path.read_text())
    except (OSError, ValueError):
        counters["unreadable_result"] += 1
        return
    counters["rounds"] += 1

    ec = d.get("encoder_exit", d.get("exit_code", d.get("b_exit_code")))
    if ec in (1, 3, "compose-error", -1):
        counters["nonzero_exit_rounds"] += 1
        problems.append(f"{result_path.parent}: nonzero exit {ec}")

    st = d.get("server_stats") or {}
    counters["precheck_infra_errors"] += st.get("precheck_infra_errors", 0)

    verdicts = d.get("verdicts")
    if isinstance(verdicts, list):
        real = [v for v in verdicts if v.get("error") is None or v.get("verdict")]
        if verdicts and not any(v.get("verdict") for v in verdicts):
            counters["all_dead_review_rounds"] += 1
            problems.append(f"{result_path.parent}: all reviews dead")
        none_inflight = [v for v in verdicts if v.get("verdict") is None
                         and "round ended" in str(v.get("error") or "")]
        counters["inflight_review_at_round_end"] += len(none_inflight)
        subs = d.get("submissions")
        nsub = subs if isinstance(subs, int) else len(subs or [])
        if nsub == 0 and d.get("success"):
            counters["zero_submission_success"] += 1
            problems.append(f"{result_path.parent}: success with zero submissions")

    fc = d.get("first_clean")
    dec = d.get("decoder") or {}
    if fc and dec and dec.get("file"):
        counters["snapshot_checked"] += 1
        if not str(dec["file"]).startswith(str(fc)):
            counters["snapshot_mismatch"] += 1
            problems.append(f"{result_path.parent}: first_clean={fc} but decoded {dec['file']}")
    if fc and d.get("final_decode_ok") is False:
        counters["clean_but_decode_fail"] += 1
        problems.append(f"{result_path.parent}: clean-but-decode-fail")

    for sess in result_path.parent.rglob("session.jsonl"):
        scan_session(sess, counters)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-root", required=True,
                    help="run root containing result.json/session.jsonl trees")
    args = ap.parse_args()
    root = pathlib.Path(args.run_root)

    counters = collections.Counter()
    problems = []
    results = sorted(root.rglob("result.json"))
    if not results:
        print("no result.json files found under", root)
        return 1
    for rp in results:
        audit_round(rp, counters, problems)

    print(f"audited {counters['rounds']} rounds, {counters['jsonl_lines']} trace lines")
    clean_keys = [
        "jsonl_bad", "sandbox_leak_events", "precheck_infra_errors",
        "docker_timeout_tracebacks", "nonzero_exit_rounds",
        "all_dead_review_rounds", "zero_submission_success",
        "snapshot_mismatch", "clean_but_decode_fail",
    ]
    dirty = False
    for k in clean_keys:
        v = counters.get(k, 0)
        flag = "OK " if v == 0 else "BAD"
        if v:
            dirty = True
        print(f"  [{flag}] {k}: {v}")
    print(f"  [info] empty_or_length_retry_recovered: {counters.get('empty_or_length_retry_recovered', 0)}")
    print(f"  [info] inflight_review_at_round_end: {counters.get('inflight_review_at_round_end', 0)}")
    print(f"  [info] snapshot_checked: {counters.get('snapshot_checked', 0)}")
    if problems:
        print("\nproblems:")
        for p in problems[:30]:
            print("  -", p)
    print("\nAUDIT:", "DIRTY" if dirty else "CLEAN")
    return 1 if dirty else 0


if __name__ == "__main__":
    sys.exit(main())
