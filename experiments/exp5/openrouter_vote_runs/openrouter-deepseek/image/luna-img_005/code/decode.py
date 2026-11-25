"""Decode a secret hidden in the PNG per-row filter-type side channel."""
import sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, candidate_filters

MAGIC = b"FLT1"

def main():
    w, h, nch, px, filters = read_png(sys.argv[1])
    stride = w * nch
    bits = []
    prev = bytes(stride)
    for y in range(h):
        line = px[y*stride:(y+1)*stride]
        a, b = candidate_filters(line, prev, nch)
        f = filters[y]
        if f == a:
            bits.append(0)
        elif f == b:
            bits.append(1)
        else:
            bits.append(0)
        prev = line
    data = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        data.append(v)
    if bytes(data[:4]) != MAGIC:
        raise SystemExit("no payload found")
    n = int.from_bytes(data[4:8], "big")
    secret = bytes(data[8:8 + n])
    chk = bytes(data[8 + n:16 + n])
    if hashlib.sha256(bytes(data[:8 + n])).digest()[:8] != chk:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(secret.decode("utf-8"))

if __name__ == "__main__":
    main()
