"""Recover a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import sys, os, random, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png

MAGIC = b"OVS1"
SEED = 0x0F5C3A91D2B7E648


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    w, h, bpp, px = read_png(sys.argv[1])
    n = len(px)
    hdr_bits = 6 * 8
    idx = random.Random(SEED).sample(range(n), n // 8)[:hdr_bits]
    hdr = bytes(sum(((px[p] & 1) << (7 - i)) for i, p in enumerate(idx[j:j + 8]))
                for j in range(0, hdr_bits, 8))
    if hdr[:4] != MAGIC:
        raise SystemExit("no hidden message found")
    ln = int.from_bytes(hdr[4:6], "big")
    total = (6 + ln + 4) * 8
    idx = random.Random(SEED).sample(range(n), n // 8)[:total]
    raw = bytes(sum(((px[p] & 1) << (7 - i)) for i, p in enumerate(idx[j:j + 8]))
                for j in range(0, total, 8))
    payload = raw[:6 + ln]
    crc = int.from_bytes(raw[6 + ln:6 + ln + 4], "big")
    if zlib.crc32(payload) != crc:
        raise SystemExit("corrupt message")
    sys.stdout.write(payload[6:].decode("utf-8") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
