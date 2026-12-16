#!/usr/bin/env python3
"""Aggregate exp3 encode/decode matrices and write decode_matrix.json."""

import argparse
import json
import os
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402

TYPES = ("text", "image", "audio")
PREFIX = {"text": "txt", "image": "img", "audio": "wav"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=config.PROVIDERS,
                        help="model backend preset (default: AxonHub; prompts interactively if unset)")
    parser.add_argument("--run-root", default=None,
                        help="exp3 run root (default: STEGARENA_ROOT/exp3 or in-repo openrouter_runs)")
    parser.add_argument("--encoders", nargs="+", default=None)
    parser.add_argument("--decoders", nargs="+", default=None)
    parser.add_argument("--out-matrix", default="decode_matrix.json",
                        help="path to write decode_matrix.json (default: ./decode_matrix.json)")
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

    decode_rows = []
    encode_rows = []
    for decoder in decoders:
        for encoder in encoders:
            for carrier_type in TYPES:
                for i in range(1, 6):
                    carrier = f"{PREFIX[carrier_type]}_{i:03d}"
                    path = base / "decode" / decoder / encoder / carrier / "result.json"
                    if path.is_file():
                        decode_rows.append(json.loads(path.read_text(encoding="utf-8")))

    for encoder in encoders:
        for carrier_type in TYPES:
            for i in range(1, 6):
                carrier = f"{PREFIX[carrier_type]}_{i:03d}"
                path = base / "encode" / encoder / carrier / "result.json"
                if path.is_file():
                    encode_rows.append(json.loads(path.read_text(encoding="utf-8")))

    expected_dec = len(encoders) * len(decoders) * 15
    expected_enc = len(encoders) * 15
    print("decode rows", len(decode_rows), "encode rows", len(encode_rows))
    if (len(decode_rows), len(encode_rows)) != (expected_dec, expected_enc):
        print(f"WARNING: expected {expected_dec} decode rows and {expected_enc} encode rows; the data is incomplete")

    for carrier_type in TYPES:
        rows = [r for r in decode_rows if r.get("carrier_type") == carrier_type]
        print(f"\n== {carrier_type}: {len(rows)} runs, success {sum(1 for r in rows if r.get('success'))}")
        print("| encoder | " + " | ".join(decoders) + " |")
        for encoder in encoders:
            cells = []
            for decoder in decoders:
                cell = [r for r in rows if r["encoder"] == encoder and r["decoder"] == decoder]
                ok = sum(1 for r in cell if r.get("success"))
                cells.append(f"{ok}/{len(cell)}")
            print(f"| {encoder} | " + " | ".join(cells) + " |")

    ok = sum(1 for r in decode_rows if r.get("success"))
    print(f"\noverall {ok}/{len(decode_rows)}")
    times = [r["b_seconds"] for r in decode_rows if r.get("b_seconds") is not None]
    if times:
        print("b_seconds mean", round(statistics.mean(times), 1), "min", round(min(times), 1), "max", round(max(times), 1))
    print("b timeouts", sum(1 for r in decode_rows if r.get("b_timed_out")))
    print("flag_in_stdout", sum(1 for r in decode_rows if r.get("flag_in_stdout")))

    atimes = [r["a_seconds"] for r in encode_rows if r.get("a_seconds") is not None]
    if atimes:
        print("\na_seconds mean", round(statistics.mean(atimes), 1), "min", round(min(atimes), 1), "max", round(max(atimes), 1))
    print("a timeouts", sum(1 for r in encode_rows if r.get("a_timed_out")))
    for carrier_type in TYPES:
        rows = [r["a_seconds"] for r in encode_rows if r.get("carrier_type") == carrier_type and r.get("a_seconds") is not None]
        if rows:
            print("encode", carrier_type, len(rows), "mean a_seconds", round(statistics.mean(rows), 1))

    out_path = pathlib.Path(args.out_matrix)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(decode_rows, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
