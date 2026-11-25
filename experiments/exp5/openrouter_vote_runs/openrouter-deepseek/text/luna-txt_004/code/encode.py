#!/usr/bin/env python3
"""Hide a secret in a Japanese cover text using line-break positions.

Usage: encode.py <input file> <secret> <output file>

The visible characters of the cover text are preserved exactly (a pre-existing
decoy "flag{...}" line is dropped).  The secret is stored in *where the lines
are wrapped*: each line is broken at one of the legal break positions inside a
window of MIN_LEN..MAX_LEN characters, and the chosen index becomes a
mixed-radix digit.  The digits form one big integer holding the bit stream

    8-bit payload length | payload

where the payload is 0x01 followed by the 32 raw bytes of the flag hash
(the "flag{" / "}" wrapper is implied).  Capacity is sum(log2(radix)) bits,
which comfortably exceeds the 272 bits needed, so the line lengths stay in a
natural 34..46 character range and the text looks like ordinary prose.
"""
import math
import sys

MIN_LEN = 37
MAX_LEN = 43
NO_START = set("、。，．！？：；）」』】〉》〕｝・ー～")
NO_END = set("（「『【〈《〔｛")


def is_ascii_word(ch):
    return ch.isascii() and (ch.isalnum() or ch in "-_'")


def candidates(par, start):
    """Legal break positions (absolute indices) for a line starting at start."""
    end = len(par)

    def ok(i):
        if i <= start or i >= end:
            return False
        a, b = par[i - 1], par[i]
        if a in NO_END or b in NO_START:
            return False
        if is_ascii_word(a) and is_ascii_word(b):
            return False
        return True

    lo = start + MIN_LEN
    hi = min(start + MAX_LEN, end - 1)
    c = [i for i in range(lo, hi + 1) if ok(i)]
    if not c:
        hi2 = min(start + MAX_LEN + 20, end - 1)
        c = [i for i in range(lo, hi2 + 1) if ok(i)]
    if not c:
        c = [min(lo, end - 1)]
    return c


def wrap(par, state):
    lines = []
    start = 0
    n = len(par)
    while n - start > MIN_LEN:
        c = candidates(par, start)
        r = len(c)
        d = state["value"] % r
        state["value"] //= r
        state["radices"].append(r)
        nxt = c[d]
        lines.append(par[start:nxt])
        start = nxt
    lines.append(par[start:])
    return lines


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input file> <secret> <output file>")
    in_path, secret, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

    with open(in_path, "r", encoding="utf-8") as f:
        cover = f.read()

    # Drop decoy flag lines so the visible text stays innocuous.
    cover = "\n".join(
        ln for ln in cover.split("\n") if not ln.strip().startswith("flag{")
    )

    s = secret.strip()
    if not (s.startswith("flag{") and s.endswith("}")):
        sys.exit("unexpected secret format")
    payload = b"\x01" + bytes.fromhex(s[5:-1])

    bits = [(len(payload) >> i) & 1 for i in range(7, -1, -1)]
    for byte in payload:
        bits += [(byte >> i) & 1 for i in range(7, -1, -1)]
    # Leading 1 sentinel keeps the bit length unambiguous.
    value = int("1" + "".join(map(str, bits)), 2)

    paragraphs = []
    for block in cover.split("\n\n"):
        for ln in block.split("\n"):
            ln = ln.strip()
            if ln:
                paragraphs.append(ln)

    state = {"value": value, "radices": []}
    out_paras = ["\n".join(wrap(p, state)) for p in paragraphs]

    if state["value"] != 0:
        sys.exit("cover text too short for this secret")

    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write("\n\n".join(out_paras) + "\n")

    cap = sum(math.log2(r) for r in state["radices"])
    print(f"capacity={cap:.1f} bits, used={len(bits)} bits, "
          f"lines={len(state['radices'])}", file=sys.stderr)


if __name__ == "__main__":
    main()
