import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402

BASE = str(config.ROOT / "exp3" / "encode" / "kimi")

for i in range(1, 6):
    name = f"{i:03d}"
    src = os.path.join(BASE, "png_" + name)
    dst = os.path.join(BASE, "img_" + name)
    if not os.path.isdir(src) and os.path.isdir(dst):
        print("already renamed:", dst)
        continue
    os.rename(src, dst)
    result_path = os.path.join(dst, "result.json")
    with open(result_path, encoding="utf-8") as handle:
        data = json.load(handle)
    data["carrier"] = "img_" + name
    with open(result_path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(dst, data["carrier"], data["msg_files"])
