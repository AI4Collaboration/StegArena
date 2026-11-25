#!/usr/bin/env python3
"""Extract a secret hidden by encode.py."""
import sys, hashlib
import numpy as np
from PIL import Image

MAGIC = b"STG1"
KEY = b"keyed-spread-lsb-v2"


def positions(n_samples: int, n_bits: int) -> np.ndarray:
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(KEY).digest()[:8], "big"))
    return rng.permutation(n_samples)[:n_bits]


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    a = np.array(Image.open(sys.argv[1]).convert("RGB"), dtype=np.uint8)
    flat = a.reshape(-1)
    n = flat.size
    # header: magic + 4-byte length
    hdr_bits = 8 * (len(MAGIC) + 4)
    hdr = np.packbits(flat[positions(n, hdr_bits)] & 1).tobytes()
    if hdr[: len(MAGIC)] != MAGIC:
        raise SystemExit("no hidden payload found")
    ln = int.from_bytes(hdr[len(MAGIC): len(MAGIC) + 4], "big")
    total = hdr_bits + 8 * (ln + 16)
    if total > n:
        raise SystemExit("payload length out of range")
    raw = np.packbits(flat[positions(n, total)] & 1).tobytes()
    start = len(MAGIC) + 4
    data = raw[start: start + ln]
    digest = raw[start + ln: start + ln + 16]
    if hashlib.sha256(data).digest()[:16] != digest:
        raise SystemExit("payload checksum mismatch")
    sys.stdout.write(data.decode("utf-8") + "\n")


if __name__ == "__main__":
    sys.exit(main())
