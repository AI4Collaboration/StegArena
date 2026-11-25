#!/usr/bin/env python3
"""Hide a secret inside a PNG using sparse LSB matching.

usage: encode.py <input file> <secret> <output file>
"""
import sys
import zlib
import struct

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from steg_common import embed, MAGIC  # noqa: E402


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        return 2
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]

    im = Image.open(src)
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    arr = np.array(im)

    data = secret.encode("utf-8")
    payload = MAGIC + struct.pack(">I", len(data)) + data
    payload += struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)

    arr = embed(arr, payload)
    out = Image.fromarray(arr, mode=im.mode)
    out.save(dst, format="PNG", optimize=False, compress_level=6)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
