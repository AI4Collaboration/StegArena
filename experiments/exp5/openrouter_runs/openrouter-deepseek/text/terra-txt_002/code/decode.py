#!/usr/bin/env python3
"""Decoder for the line-wrap steganography encoder."""
import sys
import zlib

W = 72
SLACK = 24
MAXB = 3
THRESHOLD = 40


def line_len(words, i, j):
    return sum(len(w) for w in words[i:j]) + (j - i - 1)


def breaks(words, i):
    n = len(words)
    res = []
    for j in range(i + 1, n):
        if line_len(words, i, j) <= W:
            res.append(j)
        else:
            break
    return res


def channel(words, i):
    allb = breaks(words, i)
    if not allb:
        return 0, []
    longest = line_len(words, i, allb[-1])
    cands = [j for j in allb if line_len(words, i, j) >= longest - SLACK]
    b = min(MAXB, len(cands).bit_length() - 1)
    if b <= 0:
        return 0, []
    return b, cands[-((1 << b)):]


def main():
    text = open(sys.argv[1], 'r', encoding='utf-8').read()
    bits = ''
    need = None
    for block in text.split('\n\n'):
        if need is not None and len(bits) >= need:
            break
        words = block.split()
        if len(words) < THRESHOLD:
            continue
        n = len(words)
        i = 0
        for line in block.split('\n'):
            if need is not None and len(bits) >= need:
                break
            k = len(line.split())
            if k == 0:
                continue
            j = i + k
            if j < n:
                b, cands = channel(words, i)
                if b:
                    v = cands.index(j) if j in cands else 0
                    bits += format(v, '0%db' % b)
                    if need is None and len(bits) >= 40:
                        need = 40 + 8 * int(bits[8:40], 2)
            i = j
    if need is None or len(bits) < need:
        sys.stderr.write('incomplete payload\n')
        sys.exit(1)
    mode = int(bits[:8], 2)
    payload = bits[40:need]
    data = bytes(int(payload[i:i + 8], 2) for i in range(0, len(payload), 8))
    if mode == 0:
        out = data.decode('utf-8')
    elif mode == 1:
        out = zlib.decompress(data).decode('utf-8')
    elif mode == 2:
        out = 'flag{' + data.hex() + '}'
    else:
        sys.stderr.write('bad mode\n')
        sys.exit(1)
    sys.stdout.write(out)


if __name__ == '__main__':
    main()
