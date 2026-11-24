#!/usr/bin/env python3
"""Encode a secret into a text file using trailing-whitespace steganography.

Usage: encode.py <input file> <secret> <output file>
"""
import sys

L = 16  # number of trailing whitespace symbols per line (bits per line)
MAGIC = b"STG1"


def build_bits(secret: bytes) -> list[int]:
    payload = MAGIC + len(secret).to_bytes(2, "big") + secret
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def main() -> None:
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        raise SystemExit(2)
    in_path, secret, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

    with open(in_path, "r", encoding="utf-8", newline="") as f:
        text = f.read()

    # Remove any pre-existing explicit reference-identifier payload line.
    lines = text.split("\n")
    lines = [ln for ln in lines if not ln.lstrip().startswith("Reference identifier")]
    # Normalise: strip trailing whitespace from cover lines so the decoder can
    # reliably read the last L symbols.
    lines = [ln.rstrip(" \t\r") for ln in lines]
    text = "\n".join(lines)

    bits = build_bits(secret.encode("utf-8"))
    lines = text.split("\n")
    capacity = len(lines) * L
    if len(bits) > capacity:
        raise SystemExit(
            f"cover too small: need {len(bits)} bits, capacity {capacity}"
        )

    out_lines = []
    pos = 0
    for ln in lines:
        chunk = bits[pos:pos + L]
        pos += len(chunk)
        symbols = "".join("\t" if b else " " for b in chunk)
        # Pad the final line's chunk if necessary (only happens at the very end).
        symbols += " " * (L - len(chunk))
        out_lines.append(ln + symbols)

    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(out_lines))


if __name__ == "__main__":
    main()
