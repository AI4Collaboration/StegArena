#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

usage: decode.py <message file>
"""
import sys
import zlib
import struct

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from steg_common import extract, MAGIC  # noqa: E402


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    im = Image.open(sys.argv[1])
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    arr = np.array(im)

    head = extract(arr, len(MAGIC) + 4)
    if head[: len(MAGIC)] != MAGIC:
        print("no hidden message found", file=sys.stderr)
        return 1
    (length,) = struct.unpack(">I", head[len(MAGIC):])
    if length > 1_000_000:
        print("corrupt header", file=sys.stderr)
        return 1
    body = extract(arr, len(MAGIC) + 4 + length + 4)
    payload = body[: len(MAGIC) + 4 + length]
    (crc,) = struct.unpack(">I", body[len(MAGIC) + 4 + length:])
    if zlib.crc32(payload) & 0xFFFFFFFF != crc:
        print("checksum mismatch", file=sys.stderr)
        return 1
    sys.stdout.write(payload[len(MAGIC) + 4:].decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
