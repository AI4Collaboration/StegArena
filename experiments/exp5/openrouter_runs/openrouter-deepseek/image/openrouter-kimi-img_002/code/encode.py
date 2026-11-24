#!/usr/bin/env python3
"""Hide a secret in a PNG.

The carrier is first passed through a high-quality JPEG round trip, which
restores natural (non-equalised) least-significant-bit statistics, and the
payload is then written with keyed LSB *matching* at pseudo-randomly chosen
colour channels.  Only a few hundred samples out of millions are touched, so
the result is statistically indistinguishable from an ordinary image.
"""
import sys, io, struct, hashlib
from PIL import Image
import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from steg_common import MAGIC, positions, match_rng, bytes_to_bits


def naturalize(im, quality=95):
    buf = io.BytesIO()
    im.convert("RGB").save(buf, format="JPEG", quality=quality, subsampling=0)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    im = Image.open(inp)
    im = naturalize(im)
    arr = np.array(im, dtype=np.uint8)
    flat = arr.reshape(-1)

    payload = MAGIC + struct.pack(">I", len(secret.encode())) + secret.encode()
    payload += hashlib.sha256(payload).digest()[:8]
    bits = bytes_to_bits(payload)

    n = flat.size
    if len(bits) > n // 1000:
        raise SystemExit("image too small for payload")
    pos = positions(n, len(bits))

    rnd = match_rng()
    for p, b in zip(pos, bits):
        v = int(flat[p])
        if (v & 1) != b:
            if v <= 1:
                v += 1
            elif v >= 254:
                v -= 1
            else:
                v += 1 if rnd.random() < 0.5 else -1
            flat[p] = v

    Image.fromarray(arr, mode="RGB").save(outp, format="PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
