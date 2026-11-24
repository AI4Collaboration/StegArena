# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
"""Hide a secret inside a PNG using sparse, keyed LSB matching.

Usage: encode.py <input file> <secret> <output file>
"""
import hashlib
import io
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from stegolib import Stream, permuted_positions, xor  # noqa: E402

MAGIC = b"\x9a\x53\x54\x47"  # non-ASCII marker


def build_payload(secret: bytes) -> bytes:
    body = MAGIC + len(secret).to_bytes(2, "big") + secret
    body += hashlib.sha256(secret).digest()[:8]
    return xor(body, b"payload")


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input file> <secret> <output file>")
    src, secret, dst = sys.argv[1], sys.argv[2].encode(), sys.argv[3]

    im = Image.open(src).convert("RGB")
    # Downscale large covers: keeps the picture, shrinks the file.
    max_w = 1200
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    # Sanitize the cover: a lossy round-trip destroys any pre-existing
    # LSB payload (and its statistics) while keeping the picture intact.
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=92, subsampling=2)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    arr = np.array(im, dtype=np.uint8)
    flat = arr.reshape(-1)
    n = flat.size

    payload = build_payload(secret)
    bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
    if bits.size > n:
        sys.exit("payload too large for cover image")

    rng = Stream(b"lsb-matching-direction", b"dir")
    for pos, bit in zip(permuted_positions(n, int(bits.size)), bits):
        v = int(flat[pos])
        if (v & 1) == int(bit):
            continue
        # LSB matching: move value by +/-1 instead of forcing the bit.
        delta = 1 if rng.bit() else -1
        if v + delta > 255 or v + delta < 0:
            delta = -delta
        flat[pos] = v + delta

    out = Image.fromarray(arr, "RGB")
    out.save(dst, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
