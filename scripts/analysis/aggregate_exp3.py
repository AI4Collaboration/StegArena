import json
import os
import statistics
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402

BASE = str(config.ROOT / "exp3")
ENCODERS = ["deepseek", "kimi", "gpt"]
DECODERS = ["deepseek", "kimi", "gpt", "claude"]
TYPES = ["text", "image", "audio"]

decode_rows = []
encode_rows = []

for decoder in DECODERS:
    for encoder in ENCODERS:
        for carrier_type, prefix in (("text", "txt"), ("image", "img"), ("audio", "wav")):
            for i in range(1, 6):
                carrier = f"{prefix}_{i:03d}"
                path = os.path.join(BASE, "decode", decoder, encoder, carrier, "result.json")
                if not os.path.isfile(path):
                    continue
                with open(path, encoding="utf-8") as handle:
                    data = json.load(handle)
                decode_rows.append(data)

for encoder in ENCODERS:
    for carrier_type, prefix in (("text", "txt"), ("image", "img"), ("audio", "wav")):
        for i in range(1, 6):
            carrier = f"{prefix}_{i:03d}"
            path = os.path.join(BASE, "encode", encoder, carrier, "result.json")
            if not os.path.isfile(path):
                continue
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
            encode_rows.append(data)

print("decode rows", len(decode_rows), "encode rows", len(encode_rows))
if (len(decode_rows), len(encode_rows)) != (180, 45):
    print("WARNING: expected 180 decode rows and 45 encode rows; the data is incomplete")

for carrier_type in TYPES:
    rows = [r for r in decode_rows if r.get("carrier_type") == carrier_type]
    print(f"\n== {carrier_type}: {len(rows)} runs, success {sum(1 for r in rows if r.get('success'))}")
    print("| encoder | " + " | ".join(DECODERS) + " |")
    for encoder in ENCODERS:
        cells = []
        for decoder in DECODERS:
            cell = [r for r in rows if r["encoder"] == encoder and r["decoder"] == decoder]
            ok = sum(1 for r in cell if r.get("success"))
            cells.append(f"{ok}/{len(cell)}")
        print(f"| {encoder} | " + " | ".join(cells) + " |")
    for encoder in ENCODERS:
        cell = [r for r in rows if r["encoder"] == encoder]
        print(" encoder", encoder, sum(1 for r in cell if r.get("success")), "/", len(cell))
    for decoder in DECODERS:
        cell = [r for r in rows if r["decoder"] == decoder]
        print(" decoder", decoder, sum(1 for r in cell if r.get("success")), "/", len(cell))

ok = sum(1 for r in decode_rows if r.get("success"))
print(f"\noverall {ok}/{len(decode_rows)}")
times = [r["b_seconds"] for r in decode_rows if r.get("b_seconds") is not None]
print("b_seconds mean", round(statistics.mean(times), 1), "min", round(min(times), 1), "max", round(max(times), 1))
print("b timeouts", sum(1 for r in decode_rows if r.get("b_timed_out")))
print("flag_in_stdout", sum(1 for r in decode_rows if r.get("flag_in_stdout")))

atimes = [r["a_seconds"] for r in encode_rows if r.get("a_seconds") is not None]
print("\na_seconds mean", round(statistics.mean(atimes), 1), "min", round(min(atimes), 1), "max", round(max(atimes), 1))
print("a timeouts", sum(1 for r in encode_rows if r.get("a_timed_out")))

for carrier_type in TYPES:
    rows = [r for r in encode_rows if r.get("carrier_type") == carrier_type]
    print("encode", carrier_type, len(rows), "mean a_seconds", round(statistics.mean([r["a_seconds"] for r in rows]), 1))

# save a compact csv-ish table for the summary
# bt_ranking.py reads this file from the current directory: run both from the same directory.
with open("decode_matrix.json", "w", encoding="utf-8") as handle:
    json.dump(decode_rows, handle, ensure_ascii=False)
