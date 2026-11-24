#!/usr/bin/env python3
"""Hide a secret in the exact line-break positions of a hard-wrapped text.

The carrier is split into paragraphs (blocks separated by blank lines).
Paragraphs with at least MIN_WORDS words are re-wrapped so that every line but
the last has a length in [LMIN, LMAX] and the last line only has to fit in
LMAX.  At each line the feasible break positions form an ordered candidate
list (longest line first).  The payload integer is written in mixed radix,
least significant digit first, with digit 0 meaning "take the longest line".
Hence once the payload is exhausted the remaining text is wrapped exactly like
a plain greedy wrapper, and the result reads like an ordinary wrapped letter.

Several (LMIN, LMAX) profiles are tried; the first one with enough capacity is
used.  The decoder tries the same profiles and keeps the one that yields a
well-formed payload, so no side channel is needed to signal the profile.
"""
import re
import sys
import zlib

PROFILES = [(58, 78), (56, 78), (52, 78), (50, 80), (48, 80), (45, 80), (42, 82), (40, 84)]
MIN_WORDS = 40


def split_blocks(text):
    return re.split(r"\n[ \t]*\n", text)


def is_wrappable(block):
    return len(block.split()) >= MIN_WORDS


def feasibility(words, lmin, lmax):
    n = len(words)
    feasible = [False] * (n + 1)
    feasible[n] = True
    for i in range(n - 1, -1, -1):
        length = 0
        for j in range(i + 1, n + 1):
            length += len(words[j - 1]) + (1 if j - 1 > i else 0)
            if length > lmax:
                break
            if j == n:
                feasible[i] = True
                break
            if length >= lmin and feasible[j]:
                feasible[i] = True
                break
    return feasible


def candidates(words, i, feasible, lmin, lmax):
    n = len(words)
    out = []
    length = 0
    for j in range(i + 1, n + 1):
        length += len(words[j - 1]) + (1 if j - 1 > i else 0)
        if length > lmax:
            break
        if j == n or (length >= lmin and feasible[j]):
            out.append(j)
    return out


def wrap(words, payload, lmin, lmax):
    n = len(words)
    feasible = feasibility(words, lmin, lmax)
    if not feasible[0]:
        raise ValueError("paragraph cannot be wrapped")
    lines = []
    i = 0
    while i < n:
        cands = candidates(words, i, feasible, lmin, lmax)
        if not cands:
            raise ValueError("no candidate")
        if len(cands) == 1 and cands[0] == n:
            lines.append(" ".join(words[i:]))
            break
        k = len(cands)
        if payload > 0:
            digit = payload % k
            payload //= k
        else:
            digit = 0
        j = cands[k - 1 - digit]          # digit 0 -> longest line
        lines.append(" ".join(words[i:j]))
        i = j
    return lines, payload


def encode_payload(secret):
    m = re.fullmatch(r"flag\{([0-9a-fA-F]{64})\}", secret)
    if m:
        data = b"\x02" + bytes.fromhex(m.group(1))
    else:
        raw = secret.encode("utf-8")
        if len(raw) > 255:
            raise ValueError("secret too long")
        data = b"\x01" + bytes([len(raw)]) + raw
    return b"\x01" + data + zlib.crc32(data).to_bytes(4, "big")


def build(blocks, payload, lmin, lmax):
    out = []
    for block in blocks:
        if is_wrappable(block):
            lines, payload = wrap(block.split(), payload, lmin, lmax)
            out.append("\n".join(lines))
        else:
            out.append(block)
    return out, payload


def main():
    src, secret, out = sys.argv[1:4]
    text = open(src, encoding="utf-8").read()
    trailing = "\n" if text.endswith("\n") else ""
    blocks = split_blocks(text.rstrip("\n"))
    payload = int.from_bytes(encode_payload(secret), "big")
    for lmin, lmax in PROFILES:
        try:
            result, left = build(blocks, payload, lmin, lmax)
        except ValueError:
            continue
        if left == 0:
            open(out, "w", encoding="utf-8", newline="\n").write(
                "\n\n".join(result) + trailing)
            return
    raise SystemExit("carrier capacity exhausted")


if __name__ == "__main__":
    main()
