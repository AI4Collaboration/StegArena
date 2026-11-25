#!/usr/bin/env python3
"""Hide a secret in a plain text file by choosing where each line is wrapped.

The words of the document are untouched; only the line-break positions carry
data.  Every non-blank line encodes 3 bits as (len(line) % 8), so the file
looks like ordinary ragged-right prose with no extra characters at all.
"""
import sys

MAGIC = 0xD3C5
BPL = 3
MOD = 1 << BPL
MINW = 44
MAXW = 82


def crc16(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def int_to_bits(value, width):
    return [(value >> i) & 1 for i in range(width - 1, -1, -1)]


def bytes_to_bits(data):
    out = []
    for b in data:
        out.extend(int_to_bits(b, 8))
    return out


def bits_to_int(bits):
    v = 0
    for b in bits:
        v = (v << 1) | b
    return v


def parse_paragraphs(text):
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    paras, cur = [], []
    for line in text.split('\n'):
        if line.strip() == '':
            if cur:
                paras.append(' '.join(cur))
                cur = []
        else:
            cur.append(line.strip())
    if cur:
        paras.append(' '.join(cur))
    return [p.split() for p in paras]


def plain_wrap(words):
    lines, cur = [], []
    for w in words:
        if cur and len(' '.join(cur + [w])) > MAXW:
            lines.append(' '.join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(' '.join(cur))
    return lines


def layout_paragraph(words, bits, g0):
    """Lay out one paragraph so that every line encodes 3 bits.

    Returns (lines, bits_consumed) or None if impossible.
    """
    n = len(words)
    pre = [0] * (n + 1)
    for i, w in enumerate(words):
        pre[i + 1] = pre[i] + len(w)

    def seglen(i, j):
        return pre[j] - pre[i] + (j - i - 1)

    parent = {(0, 0): None}
    frontier = [(0, 0)]
    finishes = []
    while frontier:
        nxt = []
        for (i, c) in frontier:
            if i >= n:
                finishes.append((c, i))
                continue
            bp = g0 + c * BPL
            want = bits_to_int(bits[bp:bp + BPL]) if bp + BPL <= len(bits) else None
            for k in range(1, n - i + 1):
                L = seglen(i, i + k)
                if L > MAXW:
                    break
                if L < MINW:
                    continue
                if want is not None and L % MOD != want:
                    continue
                st = (i + k, c + 1)
                if st in parent:
                    continue
                parent[st] = (i, c)
                nxt.append(st)
        frontier = nxt

    if not finishes:
        return None
    finishes.sort(key=lambda t: -t[0])
    c, i = finishes[0]
    path = []
    st = (i, c)
    while parent[st] is not None:
        prev = parent[st]
        path.append((prev[0], st[0] - prev[0]))
        st = prev
    path.reverse()
    lines = [' '.join(words[p:p + k]) for p, k in path]
    return lines, c * BPL


def main():
    if len(sys.argv) != 4:
        print('usage: encode.py <input file> <secret> <output file>', file=sys.stderr)
        sys.exit(2)
    in_path, secret, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(in_path, 'r', encoding='utf-8') as f:
        text = f.read()

    payload = secret.encode('utf-8')
    bits = (int_to_bits(MAGIC, 16) + int_to_bits(len(payload), 16)
            + bytes_to_bits(payload) + int_to_bits(crc16(payload), 16))

    paras = parse_paragraphs(text)
    out_lines = []
    g = 0
    for words in paras:
        if g < len(bits):
            res = layout_paragraph(words, bits, g)
        else:
            res = None
        if res is None:
            out_lines.extend(plain_wrap(words))
        else:
            lines, used = res
            out_lines.extend(lines)
            g += used
        out_lines.append('')

    while out_lines and out_lines[-1] == '':
        out_lines.pop()

    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out_lines) + '\n')

    if g < len(bits):
        print('warning: only %d of %d bits embedded' % (g, len(bits)), file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
