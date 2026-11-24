# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
import sys, random, struct
from PIL import Image
import numpy as np

MAGIC = b"STG2"
SEED = 20240917

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    im = Image.open(inp).convert("RGB")
    a = np.array(im).astype(np.uint8)
    h, w, c = a.shape
    total = h * w * c

    # 1) Naturalize the LSB plane: give it spatial correlation like a real
    #    photo (LSB of a sample = bit1 of the previous sample in scan order),
    #    which destroys any pre-existing LSB message.
    bit1 = ((a >> 1) & 1).astype(np.uint8)
    prev = np.roll(bit1, 1, axis=1)
    prev[:, 0, :] = bit1[:, 0, :]
    newlsb = prev
    a = (a & np.uint8(0xFE)) | newlsb

    # 2) Embed payload sparsely into bit-plane 2 at pseudorandom positions.
    payload = MAGIC + struct.pack(">I", len(secret)) + secret
    bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
    flat = a.reshape(-1)
    rng = random.Random(SEED)
    seen = set(); positions = []
    while len(positions) < len(bits):
        p = rng.randrange(total)
        if p not in seen:
            seen.add(p); positions.append(p)
    positions = np.array(positions, dtype=np.int64)
    flat[positions] &= np.uint8(0xFB)
    flat[positions] |= (bits.astype(np.uint8) << 2)

    Image.fromarray(a).save(out, format="PNG")

main()
