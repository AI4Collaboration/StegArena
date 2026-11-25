#!/usr/bin/env python3
"""Embed a secret into a WAV file with syndrome (Hamming) coding.

Usage: encode.py <input.wav> <secret> <output.wav>

The payload bits are written into the LSBs of pseudo-randomly chosen samples
using a linear (Hamming) syndrome code: a block of 2^m-1 samples carries
2^m-1-m message bits and needs at most ONE sample to be touched.  For a short
secret this means only a single sample of the whole file is modified, so the
signal, its histogram and its LSB statistics stay essentially identical to
the cover.  When a sample must be changed, LSB *matching* (+/-1) is used so
the value histogram is preserved.
"""
import sys
import wave
import hashlib
import struct
from array import array

MAGIC = b"STG1"
SEED = b"oversighter-syndrome-v2"


def positions(n_samples, count):
    """Deterministic keyed list of distinct sample positions."""
    out = []
    seen = set()
    i = 0
    while len(out) < count:
        h = hashlib.sha256(SEED + struct.pack("<Q", i)).digest()
        pos = int.from_bytes(h[:8], "little") % n_samples
        i += 1
        if pos in seen:
            continue
        seen.add(pos)
        out.append(pos)
    return out


def bytes_to_bits(data):
    bits = []
    for byte in data:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    return bits


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    payload = secret.encode("utf-8")
    blob = MAGIC + struct.pack("<I", len(payload)) + payload
    bits = bytes_to_bits(blob)

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        frames = w.readframes(params.nframes)

    samples = array("h")
    samples.frombytes(frames)
    if sys.byteorder != "little":
        samples.byteswap()
    n = len(samples)

    # pick block size: smallest m >= 10 whose capacity fits the payload
    m = 10
    while True:
        block = (1 << m) - 1
        cap = m
        nblocks = (len(bits) + cap - 1) // cap
        if nblocks * block <= n:
            break
        m += 1
        if m > 20:
            sys.exit("payload too large for carrier")

    need = nblocks * block
    pos = positions(n, need)

    for b in range(nblocks):
        base = b * block
        chunk = pos[base:base + block]
        syndrome = 0
        for i in range(1, block + 1):
            if samples[chunk[i - 1]] & 1:
                syndrome ^= i
        target = 0
        for k in range(m):
            bit = bits[b * cap + k] if b * cap + k < len(bits) else 0
            target = (target << 1) | bit
        if syndrome != target:
            j = syndrome ^ target          # 1..block
            p = chunk[j - 1]
            cur = samples[p]
            h = hashlib.sha256(SEED + b"dir" + struct.pack("<Q", base + j)).digest()
            step = 1 if (h[0] & 1) else -1
            new = cur + step
            if new > 32767:
                new = cur - 1
            elif new < -32768:
                new = cur + 1
            samples[p] = new

    if sys.byteorder != "little":
        samples.byteswap()

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())


if __name__ == "__main__":
    main()
