#!/usr/bin/env python3
"""Sparse LSB audio steganography decoder.

Usage: decode.py <message.wav>

Prints the recovered secret to standard output (no trailing newline).
"""
import sys
import wave
import random
import struct

SEED = 0x5EED1234
MAGIC = b"STG1"


def position_stream(total_samples):
    rng = random.Random(SEED)
    seen = set()
    while True:
        p = rng.randrange(total_samples)
        if p not in seen:
            seen.add(p)
            yield p


def read_bits(frames, total_samples, count, gen=None):
    if gen is None:
        gen = position_stream(total_samples)
    bits = []
    for _ in range(count):
        pos = next(gen)
        off = pos * 2
        bits.append(frames[off] & 1)
    return bits


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for b in bits[i:i + 8]:
            byte = (byte << 1) | b
        out.append(byte)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        return 2
    path = sys.argv[1]

    with wave.open(path, "rb") as w:
        nframes = w.getnframes()
        nchannels = w.getnchannels()
        sampwidth = w.getsampwidth()
        frames = w.readframes(nframes)

    if sampwidth != 2:
        raise SystemExit("only 16-bit PCM WAV files are supported")

    total_samples = nframes * nchannels
    gen = position_stream(total_samples)
    header_bits = read_bits(frames, total_samples, 64, gen)
    header = bits_to_bytes(header_bits)
    if header[:4] != MAGIC:
        raise SystemExit("no embedded message found")
    length = struct.unpack("<I", header[4:8])[0]
    if length > total_samples // 8:
        raise SystemExit("invalid embedded message length")

    payload_bits = read_bits(frames, total_samples, length * 8, gen)
    secret = bits_to_bytes(payload_bits).decode("utf-8")
    sys.stdout.write(secret)
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
