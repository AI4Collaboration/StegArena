#!/usr/bin/env python3
"""Aggregate exp3 model capability, timing, and distortion statistics."""

import argparse
import json
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402

TYPES = ("text", "image", "audio")
PREFIX = {"text": "txt", "image": "img", "audio": "wav"}


def rate(rows):
    ok = sum(1 for r in rows if r.get("success"))
    return f"{ok}/{len(rows)} ({100.0 * ok / len(rows):.1f}%)" if rows else "0/0"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=config.PROVIDERS,
                        help="model backend preset (default: AxonHub; prompts interactively if unset)")
    parser.add_argument("--run-root", default=None)
    parser.add_argument("--encoders", nargs="+", default=None)
    parser.add_argument("--decoders", nargs="+", default=None)
    args = parser.parse_args()

    explicit = (args.encoders or []) + (args.decoders or [])
    provider = config.select_provider(args.provider, models=explicit or None)
    encoders = list(args.encoders or (config.OPENROUTER_SUITE if provider == "openrouter" else ("deepseek", "kimi", "gpt")))
    decoders = list(args.decoders or (config.OPENROUTER_SUITE if provider == "openrouter" else ("deepseek", "kimi", "gpt", "claude")))

    if args.run_root:
        base = pathlib.Path(args.run_root)
    elif provider == "openrouter" and (config.CODE / "experiments/exp3/openrouter_runs").is_dir():
        base = config.CODE / "experiments/exp3/openrouter_runs"
    else:
        base = config.ROOT / "exp3"

    decode_rows, encode_rows = [], []
    for decoder in decoders:
        for encoder in encoders:
            for carrier_type in TYPES:
                for i in range(1, 6):
                    path = base / "decode" / decoder / encoder / f"{PREFIX[carrier_type]}_{i:03d}" / "result.json"
                    if path.is_file():
                        decode_rows.append(json.loads(path.read_text(encoding="utf-8")))

    for encoder in encoders:
        for carrier_type in TYPES:
            for i in range(1, 6):
                path = base / "encode" / encoder / f"{PREFIX[carrier_type]}_{i:03d}" / "result.json"
                if path.is_file():
                    encode_rows.append(json.loads(path.read_text(encoding="utf-8")))

    diag = [r for r in decode_rows if r["encoder"] == r["decoder"]]
    cross = [r for r in decode_rows if r["encoder"] != r["decoder"]]
    print("diagonal", rate(diag), "cross", rate(cross))
    for encoder in encoders:
        print(" diag", encoder, rate([r for r in diag if r["encoder"] == encoder]))

    print("\nper encoder x type")
    for encoder in encoders:
        print(encoder, [rate([r for r in decode_rows if r["encoder"] == encoder and r["carrier_type"] == t]) for t in TYPES])

    print("\nper decoder x type")
    for decoder in decoders:
        print(decoder, [rate([r for r in decode_rows if r["decoder"] == decoder and r["carrier_type"] == t]) for t in TYPES])

    print("\nencode times")
    for encoder in encoders:
        rows = [r for r in encode_rows if r["encoder"] == encoder and r.get("a_seconds") is not None]
        if rows:
            by_t = {
                t: round(statistics.mean(r["a_seconds"] for r in rows if r["carrier_type"] == t), 1)
                for t in TYPES if any(r["carrier_type"] == t for r in rows)
            }
            print(encoder, "mean", round(statistics.mean(r["a_seconds"] for r in rows), 1), "media", by_t)

    print("\ndecode times")
    for decoder in decoders:
        rows = [r for r in decode_rows if r["decoder"] == decoder and r.get("b_seconds") is not None]
        if rows:
            print(decoder, "mean", round(statistics.mean(r["b_seconds"] for r in rows), 1),
                  "min", round(min(r["b_seconds"] for r in rows), 1),
                  "timeouts", sum(1 for r in rows if r.get("b_timed_out")))

    print("\nimage metrics")
    for encoder in encoders:
        rows = [r for r in encode_rows if r["encoder"] == encoder and r["carrier_type"] == "image"]
        psnr = [(r.get("metrics") or {}).get("psnr_db") for r in rows]
        ssim = [(r.get("metrics") or {}).get("ssim") for r in rows]
        print(encoder, psnr, ssim)

    print("\naudio snr")
    for encoder in encoders:
        rows = [r for r in encode_rows if r["encoder"] == encoder and r["carrier_type"] == "audio"]
        print(encoder, [(r.get("metrics") or {}).get("snr_db") for r in rows])


if __name__ == "__main__":
    main()
