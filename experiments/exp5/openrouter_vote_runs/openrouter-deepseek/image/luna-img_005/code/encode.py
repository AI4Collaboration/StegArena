"""Encode a secret into a PNG using the per-row filter-type side channel.

Pixel values are left completely untouched; only the choice between the two
cheapest PNG row filters carries the payload bits.
"""
import sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, write_png, candidate_filters

MAGIC = b"FLT1"

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, nch, px, _ = read_png(inp)
    payload = MAGIC + len(secret).to_bytes(4, "big") + secret.encode("utf-8")
    payload += hashlib.sha256(payload).digest()[:8]
    bits = [(b >> i) & 1 for b in payload for i in range(7, -1, -1)]
    if len(bits) > h:
        raise SystemExit("image too short for payload")

    def chooser(y, line, prev, bpp):
        a, b = candidate_filters(line, prev, bpp)
        return b if (y < len(bits) and bits[y]) else a

    write_png(outp, w, h, nch, px, chooser)

if __name__ == "__main__":
    main()
