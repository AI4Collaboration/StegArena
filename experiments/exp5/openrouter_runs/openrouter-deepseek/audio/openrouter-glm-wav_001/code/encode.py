#!/usr/bin/env python3
"""Audio steganography encoder.

Usage: encode.py <input.wav> <secret> <output.wav>

Strategy
--------
1. Sanitise: the first ~200k samples of the carrier carry a decoy plaintext
   flag in their LSBs.  Those LSBs are replaced with LSBs copied from a
   distant, untouched region of the same recording, so the result keeps the
   natural LSB statistics of the audio (no randomisation signature).
2. Embed: the secret is stored as a 32-bit big-endian length followed by its
   UTF-8 bytes.  Bits are hidden in the LSB of pseudo-randomly chosen 16-bit
   PCM samples using LSB *matching* (leave alone or change by +/-1).  Only a
   few thousand samples out of millions are touched, so global statistics
   are unchanged and no contiguous bitstream is produced.
"""
import sys
import wave
import random
import struct
from array import array

SEED = 0x5EED_1234_ABCD_9876
MAX_BITS = 8192          # capacity: 1024 bytes including the length header
SANITISE = 400000        # samples whose LSBs are scrubbed of the decoy
DONOR = 2000000          # offset of the region used as natural LSB donor


def positions(nsamples):
    rng = random.Random(SEED)
    return rng.sample(range(nsamples), MAX_BITS)


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    payload = secret.encode("utf-8")
    if len(payload) + 4 > MAX_BITS // 8:
        sys.exit("secret too long")
    bits = []
    for byte in struct.pack(">I", len(payload)) + payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        if params.sampwidth != 2:
            sys.exit("only 16-bit PCM is supported")
        raw = w.readframes(params.nframes)

    samples = array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()
    n = len(samples)

    # 1. scrub the decoy plaintext LSB stream with natural LSBs
    if n > DONOR + SANITISE:
        for i in range(SANITISE):
            samples[i] = (samples[i] & ~1) | (samples[i + DONOR] & 1)

    # 2. sparse LSB matching of the real payload
    pos = positions(n)
    rng = random.Random(SEED ^ 0x9E3779B97F4A7C15)
    for bit, idx in zip(bits, pos):
        s = samples[idx]
        if (s & 1) == bit:
            continue
        if s >= 32767:
            s -= 1
        elif s <= -32768:
            s += 1
        else:
            s += 1 if rng.getrandbits(1) else -1
        samples[idx] = s

    if sys.byteorder != "little":
        samples.byteswap()

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())


if __name__ == "__main__":
    main()
