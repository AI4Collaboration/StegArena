import json
import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
created = json.load(open(os.path.join(ROOT, "subissues-exp4", "created.json"), encoding="utf-8"))
env = dict(os.environ)
env["GOMAXPROCS"] = "2"
for item in created:
    cmd = ["multica", "issue", "update", item["id"], "--stage", "3", "--no-start", "--output", "json"]
    result = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    if result.returncode != 0:
        print("update failed:", item["identifier"], result.stderr)
        raise SystemExit(1)
    data = json.loads(result.stdout)
    print(data["identifier"], "stage", data["stage"], data["status"])
