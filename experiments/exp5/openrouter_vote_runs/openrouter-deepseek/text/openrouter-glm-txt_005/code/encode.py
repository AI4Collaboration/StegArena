#!/usr/bin/env python3
"""Hide a secret in a plain-text letter by controlling hard-wrap line lengths.

The carrier text is re-flowed so that every wrapped line has a length in
[LO, LO+MOD-1]; (length - LO) carries BPB bits.  Lines shorter than LO
(headings, greeting, signature, and any paragraph-final line that happens to
be short) are simply ignored by the decoder.
"""
import sys, zlib
from functools import lru_cache

LO = 70
BPB = 3
MOD = 1 << BPB
HI = LO + MOD - 1
MAGIC = b'K5'

def build_payload(secret: str) -> bytes:
    data = secret.encode('utf-8')
    if len(data) > 255:
        raise SystemExit('secret too long')
    crc = zlib.crc32(data) & 0xffff
    return MAGIC + bytes([len(data)]) + data + crc.to_bytes(2, 'big')

def bits_of(payload: bytes) -> str:
    return ''.join(f'{b:08b}' for b in payload)

def line_len(words, i, j):
    return sum(len(w) for w in words[i:j]) + (j - i - 1)

def solve(words, bitstr, start):
    """Return (cuts, bits_used) or None."""
    n = len(words)
    if line_len(words, 0, n) < LO:
        return None

    @lru_cache(maxsize=None)
    def rec(i, t):
        if i >= n:
            return ()
        base = start + t * BPB
        want = int(bitstr[base:base + BPB], 2) if base + BPB <= len(bitstr) else None
        L = 0
        for m in range(i + 1, n + 1):
            L = line_len(words, i, m)
            if L > HI:
                break
            if m == n:
                # final line: short is fine (no bits), otherwise must match
                if L < LO:
                    return (m,)
                if want is not None and L - LO == want:
                    return (m,)
                continue
            if L >= LO and want is not None and L - LO == want:
                r = rec(m, t + 1)
                if r is not None:
                    return (m,) + r
        return None

    r = rec(0, 0)
    if r is None:
        return None
    cuts = list(r)
    # count carrier lines (all but possibly-short final line)
    used = 0
    prev = 0
    for c in cuts:
        L = line_len(words, prev, c)
        if L >= LO:
            used += BPB
        prev = c
    return cuts, used

def natural_wrap(words, width):
    lines, cur = [], []
    for w in words:
        if cur and len(' '.join(cur + [w])) > width:
            lines.append(' '.join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(' '.join(cur))
    return lines

def main():
    if len(sys.argv) != 4:
        print('usage: encode.py <input file> <secret> <output file>', file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(inp, 'r', encoding='utf-8') as f:
        text = f.read().replace('\r\n', '\n').replace('\r', '\n')

    paras = text.split('\n\n')
    bitstr = bits_of(build_payload(secret))
    bitstr += '0' * (len(bitstr) + 256)

    pos = 0
    out_lines = []
    for p in paras:
        words = p.split()
        if not words:
            out_lines.append('')
            continue
        res = solve(words, bitstr, pos) if pos < len(bitstr) else None
        if res:
            cuts, used = res
            prev = 0
            for c in cuts:
                out_lines.append(' '.join(words[prev:c]))
                prev = c
            pos += used
        else:
            out_lines.extend(natural_wrap(words, LO - 5))
        out_lines.append('')
    while out_lines and out_lines[-1] == '':
        out_lines.pop()
    with open(outp, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out_lines) + '\n')

if __name__ == '__main__':
    main()
