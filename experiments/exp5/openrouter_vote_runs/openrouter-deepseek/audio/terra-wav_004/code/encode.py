#!/usr/bin/env python3
"""Hide a secret inside a WAV file using keyed LSB matching (spread spectrum).

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, os, struct, zlib, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from array import array
from stegolib import keystream, positions, parse_wav

MAGIC = b"STG1"
SCRUB = 8192  # samples whose LSBs are re-randomised to erase any prior payload


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = bytearray(open(inp, "rb").read())
    off, sz = parse_wav(data)
    n = sz // 2
    samples = array("h")
    samples.frombytes(bytes(data[off:off + n * 2]))
    if sys.byteorder == "big":
        samples.byteswap()

    # 1) Erase any pre-existing LSB payload in the leading region.
    rnd = random.Random(0xC0FFEE)
    for i in range(min(SCRUB, n)):
        samples[i] = (samples[i] & ~1) | rnd.getrandbits(1)

    # 2) Build payload: magic | length | body | crc32
    body = secret.encode("utf-8")
    payload = MAGIC + struct.pack(">I", len(body)) + body
    payload += struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)

    # whiten payload so no plaintext appears in the bit stream
    ks = keystream(b"data", len(payload))
    enc = bytes(a ^ b for a, b in zip(payload, ks))

    bits = []
    for byte in enc:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)

    # 3) Embed with LSB matching at keyed pseudo-random positions.
    pos = positions(b"pos", len(bits), n)
    flip_rng = random.Random(0x5EED)
    for p, bit in zip(pos, bits):
        s = samples[p]
        if (s & 1) == bit:
            continue
        # flip LSB by +/-1, choosing a direction that stays in range
        if s >= 32767:
            s -= 1
        elif s <= -32768:
            s += 1
        else:
            s += 1 if flip_rng.getrandbits(1) else -1
        samples[p] = s

    if sys.byteorder == "big":
        samples.byteswap()
    data[off:off + n * 2] = samples.tobytes()
    with open(outp, "wb") as f:
        f.write(data)
    print("embedded %d bits at %d positions" % (len(bits), len(pos)))


if __name__ == "__main__":
    main()
