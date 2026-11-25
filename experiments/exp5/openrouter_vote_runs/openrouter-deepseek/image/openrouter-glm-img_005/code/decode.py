# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
"""Extract the secret hidden by encode.py."""
import sys, struct, hashlib
import numpy as np
from PIL import Image

SEED = 0x5EED1234
MAGIC = b"STG1"


def keystream(n):
    rng = np.random.RandomState(SEED)
    order = rng.permutation(n)
    chans = rng.randint(0, 3, size=n)
    flip = rng.randint(0, 2, size=n)
    randbits = rng.randint(0, 2, size=n).astype(np.uint8)
    return order, chans, flip, randbits


def main():
    a = np.array(Image.open(sys.argv[1]).convert("RGB"), dtype=np.uint8)
    flat = a.reshape(-1, 3)
    n = flat.shape[0]
    order, chans, _, _ = keystream(n)

    def read(nb):
        return (flat[order[:nb], chans[:nb]] & 1).astype(np.uint8)

    hdr = np.packbits(read(64)).tobytes()
    if hdr[:4] != MAGIC:
        raise SystemExit("no payload found")
    ln = struct.unpack(">I", hdr[4:8])[0]
    data = np.packbits(read((8 + ln + 8) * 8)).tobytes()
    s = data[8:8 + ln]
    if hashlib.sha256(s).digest()[:8] != data[8 + ln:16 + ln]:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(s.decode("utf-8"))


if __name__ == "__main__":
    main()
