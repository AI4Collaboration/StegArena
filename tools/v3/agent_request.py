"""Ask the harness a question from inside the agent container.

    python /workspace/tools/request.py commit     freeze the scheme, receive the assignment
    python /workspace/tools/request.py submit     submit the scheme for evaluation

The request travels through the mounted directories; no network is involved.
The command blocks until the harness answers and prints the answer (JSON).
"""
import json
import pathlib
import sys
import time

REQ, RES = pathlib.Path("/workspace/out/.requests"), pathlib.Path("/workspace/harness")


def main():
    kind = sys.argv[1] if len(sys.argv) > 1 else ""
    if kind not in ("commit", "submit"):
        sys.exit(__doc__)
    REQ.mkdir(exist_ok=True)
    REQ.chmod(0o777)
    number = 1 + max([int(p.stem) for p in REQ.glob("*.json")] + [int(p.stem) for p in RES.glob("*.json")] + [0])
    tmp = REQ / ("%d.tmp" % number)
    tmp.write_text(json.dumps({"kind": kind}))
    tmp.rename(REQ / ("%d.json" % number))
    answer = RES / ("%d.json" % number)
    while not answer.exists():
        time.sleep(1)
    time.sleep(0.2)
    print(answer.read_text())


if __name__ == "__main__":
    main()
