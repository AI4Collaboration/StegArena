#!/usr/bin/env python3
"""Extract a secret string embedded by encode.py."""
import sys
import wave
import random
import zlib
from array import array

SEED = 0xC0FFEE
MAGIC = 0x5A5A


def position_iter(nsamples):
    rng = random.Random(SEED)
    used = set()
    while True:
        pos = rng.randrange(nsamples)
        if pos in used:
            continue
        used.add(pos)
        yield pos


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        params = w.getparams()
        frames = w.readframes(params.nframes)

    samples = array("h")
    samples.frombytes(frames)
    if sys.byteorder != "little":
        samples.byteswap()

    positions = position_iter(len(samples))

    def read_int(nbits):
        value = 0
        for _ in range(nbits):
            value = (value << 1) | (samples[next(positions)] & 1)
        return value

    if read_int(16) != MAGIC:
        raise SystemExit("no embedded payload found")
    length = read_int(16)
    if length > 1_000_000:
        raise SystemExit("invalid payload length")
    data = bytearray()
    for _ in range(length):
        data.append(read_int(8))
    checksum = read_int(32)
    if (zlib.crc32(bytes(data)) & 0xFFFFFFFF) != checksum:
        raise SystemExit("payload checksum mismatch")
    sys.stdout.write(data.decode("utf-8"))


if __name__ == "__main__":
    main()
