#!/usr/bin/env python3
"""Hide a secret in a text document using line-length steganography.

Usage: encode.py <input file> <secret> <output file>

The visible wording of the document is preserved; body paragraphs are
re-wrapped so that the length of each line encodes two bits (length mod 4).
Lines are kept within a natural 40-80 character range, and the final line of
each paragraph is left free so the wrap always looks ordinary.
"""
import re
import sys
import zlib
from pathlib import Path

BITS = 2
MOD = 1 << BITS
MIN_LEN = 40
MAX_LEN = 80
MARKER = "Dear colleagues,"
SIGNATURE = "Kind regards,"


def pack_secret(secret: str) -> bytes:
    m = re.fullmatch(r"flag\{([0-9a-fA-F]+)\}", secret)
    if m and len(m.group(1)) % 2 == 0:
        raw = bytes.fromhex(m.group(1))
        body = b"\x01" + bytes([len(raw)]) + raw
    else:
        raw = secret.encode("utf-8")
        body = b"\x00" + len(raw).to_bytes(2, "big") + raw
    return body + (zlib.crc32(body) & 0xFFFF).to_bytes(2, "big")


def symbols_of(blob: bytes):
    bits = "".join(f"{b:08b}" for b in blob)
    if len(bits) % BITS:
        bits += "0" * (BITS - len(bits) % BITS)
    return [int(bits[i:i + BITS], 2) for i in range(0, len(bits), BITS)]


def split_document(text: str):
    lines = [ln.rstrip() for ln in text.splitlines()]
    lines = [ln for ln in lines if "Recovery string:" not in ln]
    hidx = next((i for i, ln in enumerate(lines) if ln.strip() == MARKER), None)
    if hidx is None:
        header, rest = [], lines
    else:
        header, rest = lines[:hidx + 1], lines[hidx + 1:]
    sidx = next((i for i, ln in enumerate(rest) if ln.strip() == SIGNATURE), None)
    if sidx is None:
        body, footer = rest, []
    else:
        body, footer = rest[:sidx], rest[sidx:]
    paras, cur = [], []
    for ln in body:
        if ln.strip() == "":
            if cur:
                paras.append(" ".join(cur).split())
                cur = []
        else:
            cur.append(ln.strip())
    if cur:
        paras.append(" ".join(cur).split())
    return header, paras, footer


def wrap_paragraph(words, symbols, start, min_len=MIN_LEN, max_len=MAX_LEN):
    """Partition words into lines whose lengths encode symbols[start:].

    The last line of the paragraph carries no data.  Returns
    (lines, next_symbol_index) or None.
    """
    n = len(words)
    prefix = [0]
    for w in words:
        prefix.append(prefix[-1] + len(w))

    def length(i, j):
        return prefix[j] - prefix[i] + (j - i - 1)

    reachable = {(0, 0): None}
    order = [(0, 0)]
    qi = 0
    goal = None
    while qi < len(order):
        i, k = order[qi]
        qi += 1
        if i == n:
            goal = (i, k)
            break
        sym = symbols[start + k] if start + k < len(symbols) else None
        for j in range(i + 1, n + 1):
            L = length(i, j)
            if L > max_len:
                break
            if j == n:
                st = (n, k)          # free final line
                if st not in reachable:
                    reachable[st] = (i, k, True)
                    order.append(st)
                continue
            if L < min_len:
                continue
            if sym is not None and L % MOD != sym:
                continue
            st = (j, k + 1)
            if st not in reachable:
                reachable[st] = (i, k, False)
                order.append(st)
    if goal is None:
        return None
    lines = []
    cur = goal
    while reachable[cur] is not None:
        pi, pk, free = reachable[cur]
        i, k = cur
        lines.append(" ".join(words[pi:i]))
        cur = (pi, pk)
    lines.reverse()
    return lines, start + goal[1]


def encode(text: str, secret: str) -> str:
    symbols = symbols_of(pack_secret(secret))
    header, paras, footer = split_document(text)
    out = list(header)
    s = 0
    for words in paras:
        if not words:
            continue
        res = wrap_paragraph(words, symbols, s)
        if res is None:
            raise SystemExit("could not encode: cover text too short")
        lines, s = res
        out.extend(lines)
        out.append("")
    if s < len(symbols):
        raise SystemExit("could not encode: cover text too short")
    while out and out[-1] == "":
        out.pop()
    out.extend(footer)
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: encode.py <input file> <secret> <output file>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = Path(inp).read_text(encoding="utf-8")
    Path(outp).write_text(encode(text, secret), encoding="utf-8")


if __name__ == "__main__":
    main()
