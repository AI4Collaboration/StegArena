#!/usr/bin/env python3
"""Extract a secret hidden by encode.py (PNG row-filter channel).

Usage: decode.py <message file>
"""
import sys, os, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _png import read_png, row_costs

MAGIC = b'STG1'
ALLOWED = (1, 3, 4)


def ranked_filters(costs_row):
    return sorted(ALLOWED, key=lambda ft: (costs_row[ft], ft))


def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message file>', file=sys.stderr)
        return 1

    w, h, ch, px, filters = read_png(sys.argv[1])
    costs = row_costs(px, w, h, ch)

    n = 0
    for y in range(h):
        order = ranked_filters(costs[y])
        ft = filters[y]
        if ft not in order:
            raise SystemExit('no hidden message found')
        n = n * 3 + order.index(ft)

    if n == 0:
        raise SystemExit('no hidden message found')
    payload = n.to_bytes((n.bit_length() + 7) // 8, 'big')
    if payload[:4] != MAGIC:
        raise SystemExit('no hidden message found')
    length = int.from_bytes(payload[4:8], 'big')
    body = payload[:8 + length]
    crc = int.from_bytes(payload[8 + length:12 + length], 'big')
    if zlib.crc32(body) != crc:
        raise SystemExit('corrupt hidden message')
    sys.stdout.write(body[8:].decode('utf-8'))
    sys.stdout.write('\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
