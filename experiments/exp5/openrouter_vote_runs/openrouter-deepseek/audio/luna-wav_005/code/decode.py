#!/usr/bin/env python3
"""Extract a secret hidden by encode.py (sparse LSB steganography)."""
import sys, wave, array, random, struct

SEED = 0x5EEDBEEF
MAGIC = b"STG1"


def position_stream(n, rng):
    seen = set()
    while True:
        p = rng.randrange(n)
        if p in seen:
            continue
        seen.add(p)
        yield p


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        frames = w.readframes(w.getnframes())

    samples = array.array("h")
    samples.frombytes(frames)
    if sys.byteorder == "big":
        samples.byteswap()

    n = len(samples)
    rng = random.Random(SEED)
    stream = position_stream(n, rng)

    def read_bytes(count):
        out = bytearray()
        acc = 0
        for i in range(count * 8):
            acc = (acc << 1) | (samples[next(stream)] & 1)
            if (i + 1) % 8 == 0:
                out.append(acc)
                acc = 0
        return bytes(out)

    header = read_bytes(len(MAGIC) + 4)
    if header[:4] != MAGIC:
        sys.exit("no hidden message found")
    length = struct.unpack("<I", header[4:8])[0]
    secret = read_bytes(length)
    sys.stdout.write(secret.decode())


if __name__ == "__main__":
    main()
