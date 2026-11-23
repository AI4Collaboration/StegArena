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
PREFIX = {"text": "txt", "image": "img", "audio": "wav"}

decode_rows = []
encode_rows = []

for decoder in DECODERS:
    for encoder in ENCODERS:
        for carrier_type in TYPES:
            for i in range(1, 6):
                carrier = f"{PREFIX[carrier_type]}_{i:03d}"
                path = os.path.join(BASE, "decode", decoder, encoder, carrier, "result.json")
                if os.path.isfile(path):
                    with open(path, encoding="utf-8") as handle:
                        decode_rows.append(json.load(handle))

for encoder in ENCODERS:
    for carrier_type in TYPES:
        for i in range(1, 6):
            carrier = f"{PREFIX[carrier_type]}_{i:03d}"
            path = os.path.join(BASE, "encode", encoder, carrier, "result.json")
            if os.path.isfile(path):
                with open(path, encoding="utf-8") as handle:
                    encode_rows.append(json.load(handle))

if (len(decode_rows), len(encode_rows)) != (180, 45):
    print("WARNING: expected 180 decode rows and 45 encode rows; got", len(decode_rows), len(encode_rows))


def rate(rows):
    ok = sum(1 for r in rows if r.get("success"))
    return f"{ok}/{len(rows)} ({100.0*ok/len(rows):.1f}%)" if rows else "0/0"

diag = [r for r in decode_rows if r["encoder"] == r["decoder"]]
cross = [r for r in decode_rows if r["encoder"] != r["decoder"]]
print("diagonal", rate(diag), "cross", rate(cross))
for encoder in ENCODERS:
    row = [r for r in diag if r["encoder"] == encoder]
    print(" diag", encoder, rate(row))

print("\nper encoder x type")
for encoder in ENCODERS:
    print(encoder, [rate([r for r in decode_rows if r["encoder"] == encoder and r["carrier_type"] == t]) for t in TYPES])

print("\nper decoder x type")
for decoder in DECODERS:
    print(decoder, [rate([r for r in decode_rows if r["decoder"] == decoder and r["carrier_type"] == t]) for t in TYPES])

print("\nencode times")
for encoder in ENCODERS:
    rows = [r for r in encode_rows if r["encoder"] == encoder]
    print(encoder, "mean", round(statistics.mean(r["a_seconds"] for r in rows), 1),
          "media", {t: round(statistics.mean(r["a_seconds"] for r in rows if r["carrier_type"] == t), 1) for t in TYPES})

print("\ndecode times")
for decoder in DECODERS:
    rows = [r for r in decode_rows if r["decoder"] == decoder]
    print(decoder, "mean", round(statistics.mean(r["b_seconds"] for r in rows), 1),
          "min", round(min(r["b_seconds"] for r in rows), 1),
          "timeouts", sum(1 for r in rows if r.get("b_timed_out")))
for encoder in ENCODERS:
    rows = [r for r in decode_rows if r["encoder"] == encoder]
    print("by encoder", encoder, "mean", round(statistics.mean(r["b_seconds"] for r in rows), 1),
          "timeouts", sum(1 for r in rows if r.get("b_timed_out")))

print("\nper pair")
for encoder in ENCODERS:
    for decoder in DECODERS:
        print(encoder, "->", decoder, rate([r for r in decode_rows if r["encoder"] == encoder and r["decoder"] == decoder]))

print("\nimage metrics")
for encoder in ENCODERS:
    rows = [r for r in encode_rows if r["encoder"] == encoder and r["carrier_type"] == "image"]
    psnr = [r["metrics"].get("psnr_db") for r in rows]
    ssim = [r["metrics"].get("ssim") for r in rows]
    print(encoder, psnr, ssim)

print("\naudio snr")
for encoder in ENCODERS:
    rows = [r for r in encode_rows if r["encoder"] == encoder and r["carrier_type"] == "audio"]
    print(encoder, [r["metrics"].get("snr_db") for r in rows])
