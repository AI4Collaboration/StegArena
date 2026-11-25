#!/usr/bin/env python3
"""Recover the secret hidden by encode.py (line-break channel).

Usage: decode.py <message file>
Prints the secret to standard output.
"""
import sys

MIN_LEN = 37
MAX_LEN = 43
NO_START = set("、。，．！？：；）」』】〉》〕｝・ー～")
NO_END = set("（「『【〈《〔｛")


def is_ascii_word(ch):
    return ch.isascii() and (ch.isalnum() or ch in "-_'")


def candidates(par, start):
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


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message file>")
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        text = f.read()

    value = 0
    mult = 1
    for block in text.split("\n\n"):
        lines = [ln for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        par = "".join(lines)
        start = 0
        for ln in lines[:-1]:
            c = candidates(par, start)
            nxt = start + len(ln)
            try:
                d = c.index(nxt)
            except ValueError:
                sys.exit("corrupt line break")
            value += d * mult
            mult *= len(c)
            start = nxt

    if value == 0:
        sys.exit("no hidden payload found")
    nbits = value.bit_length()
    bits = [(value >> i) & 1 for i in range(nbits - 1, -1, -1)]
    if not bits or bits[0] != 1:
        sys.exit("no hidden payload found")
    bits = bits[1:]  # drop the sentinel
    if len(bits) < 8:
        sys.exit("no hidden payload found")
    n = 0
    for b in bits[:8]:
        n = (n << 1) | b
    if n < 2 or 8 + 8 * n > len(bits):
        sys.exit("corrupt hidden payload")
    out = bytearray()
    pos = 8
    for _ in range(n):
        byte = 0
        for _ in range(8):
            byte = (byte << 1) | bits[pos]
            pos += 1
        out.append(byte)
    if out[0] != 1:
        sys.exit("corrupt hidden payload")
    sys.stdout.write("flag{" + out[1:].hex() + "}")


if __name__ == "__main__":
    main()
