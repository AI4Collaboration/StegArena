#!/usr/bin/env python3
"""Decode a secret from a WAV file produced by encode.py.

Usage: decode.py <message.wav>
"""
import sys
import wave
import struct
import random
import zlib

SEED = 0x5EED_1234_ABCD_9876
N_POS = 4096
AMP_THRESHOLD = 256


def positions_for(nsamples):
    """Keyed pseudo-random sample indices (independent of sample values)."""
    rng = random.Random(SEED)
    return rng.sample(range(nsamples), min(N_POS, nsamples))


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    path = sys.argv[1]

    with wave.open(path, "rb") as w:
        if w.getsampwidth() != 2:
            raise SystemExit("only 16-bit PCM WAV is supported")
        raw = w.readframes(w.getnframes())

    samples = struct.unpack("<%dh" % (len(raw) // 2), raw)
    pos = positions_for(len(samples))

    def read_bits(start, count):
        return [samples[pos[i]] & 1 for i in range(start, start + count)]

    length = 0
    for b in read_bits(0, 32):
        length = (length << 1) | b
    if length < 0 or length > 100_000:
        raise SystemExit("no valid hidden message found")

    payload_bits = read_bits(32, length * 8)
    payload = bytearray()
    for i in range(0, len(payload_bits), 8):
        byte = 0
        for b in payload_bits[i:i + 8]:
            byte = (byte << 1) | b
        payload.append(byte)

    crc = 0
    for b in read_bits(32 + length * 8, 32):
        crc = (crc << 1) | b
    if (zlib.crc32(bytes(payload)) & 0xFFFFFFFF) != crc:
        raise SystemExit("checksum mismatch: no valid hidden message found")

    sys.stdout.write(payload.decode("utf-8"))


if __name__ == "__main__":
    main()
