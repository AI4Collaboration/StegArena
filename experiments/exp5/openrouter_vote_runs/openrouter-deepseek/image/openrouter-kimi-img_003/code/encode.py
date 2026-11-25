#!/usr/bin/env python3
"""Hide a secret inside a PNG image without altering a single pixel.

The payload is encoded in the per-row PNG filter-type choices (a lossless,
pixel-preserving channel).  Every row keeps one of the three filter types
that a normal photographic encoder would use (Sub / Average / Paeth); the
particular choice among them carries the data.

Usage: encode.py <input file> <secret> <output file>
"""
import sys, os, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _png import read_png, write_png, row_costs

MAGIC = b'STG1'
ALLOWED = (1, 3, 4)          # filter types used by ordinary photo encoders


def ranked_filters(costs_row):
    """Deterministic ranking of the allowed filters, cheapest first."""
    return sorted(ALLOWED, key=lambda ft: (costs_row[ft], ft))


def main():
    if len(sys.argv) != 4:
        print('usage: encode.py <input> <secret> <output>', file=sys.stderr)
        return 1
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    w, h, ch, px, _orig_filters = read_png(inp)
    data = secret.encode('utf-8')
    payload = MAGIC + len(data).to_bytes(4, 'big') + data
    payload += zlib.crc32(payload).to_bytes(4, 'big')

    n = int.from_bytes(payload, 'big')
    rows = h
    if n >= 3 ** rows:
        raise SystemExit('image too small for payload')

    # base-3 digits, most significant first, padded to exactly `rows` digits
    digits = [0] * rows
    i = rows - 1
    while n > 0:
        n, r = divmod(n, 3)
        digits[i] = r
        i -= 1

    costs = row_costs(px, w, h, ch)
    filters = []
    for y in range(h):
        order = ranked_filters(costs[y])
        filters.append(order[digits[y]])

    write_png(outp, w, h, ch, px, filters)
    return 0


if __name__ == '__main__':
    sys.exit(main())
