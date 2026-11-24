#!/usr/bin/env python3
"""Hide a secret inside an image using keyed, scattered LSB embedding.

The whole LSB plane is first rewritten so that it statistically resembles a
natural image (LSB correlated with bit-1 plus pseudo-random noise), which also
destroys any payload that was previously stored there.  The secret is then
encrypted and spread over keyed pseudo-random pixel positions.

Usage: encode.py <input file> <secret> <output file>
"""
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from stegolib import MAGIC, bytes_to_bits, noise_mask, positions, xor


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input> <secret> <output>")
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]

    arr = np.array(Image.open(src).convert("RGB"), dtype=np.uint8)
    flat = arr.reshape(-1)
    total = flat.size

    # 1) Rewrite the entire LSB plane: LSB = bit1 XOR noise.
    mask = np.frombuffer(noise_mask(total), dtype=np.uint8)
    flat[:] = (flat & 0xFE) | (((flat >> 1) & 1) ^ mask)

    # 2) Build the encrypted payload: magic | length | secret
    payload = MAGIC + len(secret.encode()).to_bytes(4, "big") + secret.encode()
    bits = bytes_to_bits(xor(payload))

    # 3) Scatter the bits over keyed pseudo-random pixel positions.
    for p, b in zip(positions(len(bits), total), bits):
        flat[p] = (flat[p] & 0xFE) | b

    Image.fromarray(arr, "RGB").save(dst, format="PNG")
    print(f"embedded {len(bits)} bits into {dst}")


if __name__ == "__main__":
    main()
