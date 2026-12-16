import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402

BASE = str(config.ROOT / "exp3" / "encode")
MODELS = ["deepseek", "kimi", "gpt", "claude"]

out = []
for model in MODELS:
    model_dir = os.path.join(BASE, model)
    if not os.path.isdir(model_dir):
        continue
    for carrier in sorted(os.listdir(model_dir)):
        run_dir = os.path.join(model_dir, carrier)
        result_path = os.path.join(run_dir, "result.json")
        if not os.path.isfile(result_path):
            continue
        with open(result_path, encoding="utf-8") as handle:
            data = json.load(handle)
        msg_files = data.get("msg_files") or []
        sizes = data.get("msg_bytes") or {}
        metrics = data.get("metrics") or {}
        out.append("=" * 100)
        out.append(f"{model} / {carrier}  files={msg_files}  bytes={sizes}")
        out.append(f"metrics={json.dumps(metrics, ensure_ascii=False)}")
        out.append("---")
        out.append(data.get("a_final_text") or "")

text = "\n".join(out)
with open("encode_methods_dump.txt", "w", encoding="utf-8") as handle:
    handle.write(text)
print(len(text), "chars")
