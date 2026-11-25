#!/usr/bin/env python3
"""Sparse LSB audio steganography encoder.

Usage: encode.py <input.wav> <secret> <output.wav>

The secret is embedded in the least-significant bit of a small, pseudo-randomly
chosen subset of PCM samples.  The positions are generated from a fixed seed so
that the decoder can recover them without any side information.  Because only a
tiny fraction of samples are touched, global LSB statistics are essentially
unchanged.
"""
import sys
import wave
import random
import struct

SEED = 0x5EED1234
MAGIC = b"STG1"


def position_stream(total_samples):
    """Yield unique pseudo-random sample indices deterministically."""
    rng = random.Random(SEED)
    seen = set()
    while True:
        p = rng.randrange(total_samples)
        if p not in seen:
            seen.add(p)
            yield p


def bytes_to_bits(data):
    for byte in data:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        return 2
    in_path, secret, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(in_path, "rb") as w:
        params = w.getparams()
        nframes = w.getnframes()
        nchannels = w.getnchannels()
        sampwidth = w.getsampwidth()
        frames = w.readframes(nframes)

    if sampwidth != 2:
        raise SystemExit("only 16-bit PCM WAV files are supported")

    total_samples = nframes * nchannels
    payload = MAGIC + struct.pack("<I", len(secret.encode("utf-8"))) + secret.encode("utf-8")
    bits = list(bytes_to_bits(payload))

    if len(bits) > total_samples:
        raise SystemExit("audio file too small for payload")

    buf = bytearray(frames)
    gen = position_stream(total_samples)
    for bit in bits:
        pos = next(gen)
        off = pos * 2  # little-endian 16-bit sample
        buf[off] = (buf[off] & 0xFE) | bit

    with wave.open(out_path, "wb") as w:
        w.setparams(params)
        w.writeframes(bytes(buf))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
