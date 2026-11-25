#!/usr/bin/env python3
"""Encode a secret in the line lengths of a natural-looking text file.

Usage: encode.py <input file> <secret> <output file>

The cover text is cleaned of any reference identifiers and re-flowed so that
the length of every non-blank line, modulo 8, carries three bits of the
payload.  A two-byte big-endian length prefix makes the payload
self-delimiting.  Words and punctuation are untouched; only the line breaks
are chosen, and the chosen breaks are the ones that look most like ordinary
justified prose.
"""
import sys

BITS_PER_LINE = 3
MOD = 1 << BITS_PER_LINE
MIN_LEN = 1


def clean_cover(text: str) -> str:
    kept = []
    for line in text.splitlines():
        low = line.lower()
        if "reference identifier" in low or "flag{" in low:
            continue
        kept.append(line.rstrip())
    out = []
    blank = False
    for line in kept:
        if not line.strip():
            if not blank:
                out.append("")
            blank = True
        else:
            out.append(line)
            blank = False
    return "\n".join(out).strip("\n") + "\n"


def paragraphs(text: str):
    paras = []
    for block in text.split("\n\n"):
        words = block.split()
        if words:
            paras.append(words)
    return paras


def line_cost(L, desired):
    c = (L - desired) ** 2
    if L < 40:
        c += (40 - L) ** 2 * 4
    if L > 80:
        c += (L - 80) ** 2 * 2
    return c


def build_lines(paras, chunks, max_len, desired):
    words = []
    para_end = set()
    for p in paras:
        words.extend(p)
        para_end.add(len(words))
    n = len(words)
    target = len(chunks)

    best = [dict() for _ in range(n + 1)]
    best[0][0] = (0.0, None, None)

    for i in range(n):
        if not best[i]:
            continue
        pe = i + 1
        while pe < n and pe not in para_end:
            pe += 1
        for ci, (cost, _, _) in list(best[i].items()):
            L = 0
            for j in range(i + 1, pe + 1):
                w = words[j - 1]
                L += len(w) if j == i + 1 else 1 + len(w)
                if L > max_len:
                    break
                if ci >= target:
                    nci = ci
                    c = cost + line_cost(L, desired)
                else:
                    if (L % MOD) != chunks[ci]:
                        continue
                    nci = ci + 1
                    c = cost + line_cost(L, desired)
                old = best[j].get(nci)
                if old is None or c < old[0]:
                    best[j][nci] = (c, i, ci)

    finals = [(v[0], k) for k, v in best[n].items() if k >= target]
    if not finals:
        return None
    _, ci = min(finals)
    i = n
    line_ends = []
    while i != 0:
        _, pi, pci = best[i][ci]
        line_ends.append(i)
        i, ci = pi, pci
    line_ends.reverse()

    lines = []
    start = 0
    for e in line_ends:
        lines.append((start, e, " ".join(words[start:e])))
        start = e
    return lines


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("usage: encode.py <input file> <secret> <output file>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(inp, "r", encoding="utf-8", errors="replace") as f:
        cover = clean_cover(f.read())
    paras = paragraphs(cover)

    payload = secret.encode("utf-8")
    if len(payload) > 0xFFFF:
        raise SystemExit("secret too long")
    data = len(payload).to_bytes(2, "big") + payload
    bits = "".join(format(b, "08b") for b in data)
    chunks = [int(bits[k:k + BITS_PER_LINE], 2)
              for k in range(0, len(bits), BITS_PER_LINE)]

    result = None
    for max_len in (120, 112, 104, 96, 88, 80):
        for desired in (72, 68, 64, 60, 56):
            if desired > max_len:
                continue
            result = build_lines(paras, chunks, max_len, desired)
            if result is not None:
                break
        if result is not None:
            break
    if result is None:
        raise SystemExit("could not fit payload into cover text")

    out_lines = []
    prev_end = 0
    for start, end, line in result:
        if start != prev_end:
            out_lines.append("")
        out_lines.append(line)
        prev_end = end
    with open(outp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
