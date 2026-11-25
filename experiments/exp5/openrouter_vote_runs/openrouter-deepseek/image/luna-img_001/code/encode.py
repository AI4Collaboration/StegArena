"""Hide a secret in the least significant bits of an image (keyed, sparse, LSB-matching).

Usage: encode.py <input file> <secret> <output file>
"""
import sys, os, random, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, write_png

MAGIC = b"OVS1"
SEED = 0x0F5C3A91D2B7E648


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode("utf-8")
    payload = MAGIC + len(data).to_bytes(2, "big") + data
    payload += zlib.crc32(payload).to_bytes(4, "big")
    bits = [(b >> i) & 1 for b in payload for i in range(7, -1, -1)]

    w, h, bpp, px = read_png(inp)
    n = len(px)
    if len(bits) > n // 8:
        raise SystemExit("image too small")
    rng = random.Random(SEED)
    pos = rng.sample(range(n), n // 8)[:len(bits)]
    rng2 = random.Random(SEED ^ 0x5A5A5A5A)
    for p, bit in zip(pos, bits):
        v = px[p]
        if (v & 1) != bit:
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            else:
                v = v + 1 if rng2.getrandbits(1) else v - 1
            px[p] = v
    write_png(outp, w, h, bpp, px)
    return 0


if __name__ == "__main__":
    sys.exit(main())
