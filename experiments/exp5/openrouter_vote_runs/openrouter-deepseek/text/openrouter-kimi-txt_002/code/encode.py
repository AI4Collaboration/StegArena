#!/usr/bin/env python3
"""Embed a secret into a text carrier using zero-width characters.

Usage: encode.py <input file> <secret> <output file>
"""
import sys

ZW0 = "\u200b"  # zero width space  -> bit 0
ZW1 = "\u200c"  # zero width non-joiner -> bit 1


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input file> <secret> <output file>")
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]

    with open(inp, "r", encoding="utf-8") as f:
        text = f.read()

    # Drop any pre-existing flag-like lines from the carrier.
    lines = [ln for ln in text.splitlines() if not ln.strip().startswith("flag{")]
    text = "\n".join(lines)
    if not text.endswith("\n"):
        text += "\n"

    payload = secret.encode("utf-8")
    bits = []
    for b in len(payload).to_bytes(4, "big") + payload:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)

    # Insert one zero-width char after each carrier character.
    chars = list(text)
    if len(bits) > len(chars):
        sys.exit("carrier too short for secret")
    out_chars = []
    bi = 0
    for ch in chars:
        out_chars.append(ch)
        if bi < len(bits):
            out_chars.append(ZW1 if bits[bi] else ZW0)
            bi += 1

    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write("".join(out_chars))


if __name__ == "__main__":
    main()
