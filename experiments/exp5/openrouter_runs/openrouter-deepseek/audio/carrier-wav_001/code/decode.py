#!/usr/bin/env python3
"""Extract a secret hidden by encode.py.

Usage: decode.py <message.wav>
"""
import sys, wave, random, struct, zlib

KEY = 0x5EEDC0DE
MAGIC = b"STG1"
MAX_POS = 8 * (8 + 4 + 65536)


def read_bits(raw, positions, count):
    out = bytearray()
    cur = 0
    n = 0
    for pos in positions[:count]:
        val = struct.unpack_from("<h", raw, pos * 2)[0]
        cur = (cur << 1) | (val & 1)
        n += 1
        if n == 8:
            out.append(cur)
            cur = 0
            n = 0
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    with wave.open(sys.argv[1], "rb") as w:
        raw = w.readframes(w.getnframes())
    nsamples = len(raw) // 2

    rng = random.Random(KEY)
    # Generate the same pseudo-random position stream as the encoder.
    positions = rng.sample(range(nsamples), min(nsamples, MAX_POS))

    header = read_bits(raw, positions, 8 * 8)
    if header[:4] != MAGIC:
        raise SystemExit("no hidden message found")
    length = struct.unpack(">I", header[4:8])[0]
    total = 8 + length + 4
    data = read_bits(raw, positions, 8 * total)
    packet = data[: 8 + length]
    crc = struct.unpack(">I", data[8 + length : 8 + length + 4])[0]
    if zlib.crc32(packet) & 0xFFFFFFFF != crc:
        raise SystemExit("corrupt hidden message")
    sys.stdout.write(packet[8:].decode("utf-8"))


if __name__ == "__main__":
    main()
