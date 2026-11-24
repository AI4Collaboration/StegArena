#!/usr/bin/env python3
"""Extract a secret embedded by encode.py (keyed LSB matching)."""
import sys, wave, random, struct, zlib

KEY = 0x5EED1A2B3C4D9F01
MAGIC = b"STG1"
REPEAT = 5
POOL = 1 << 20


def positions(nsamples, count):
    rng = random.Random(KEY)
    k = min(POOL, nsamples)
    pool = rng.sample(range(nsamples), k)
    if count > k:
        raise SystemExit("no hidden data")
    return pool[:count]


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    with wave.open(sys.argv[1], "rb") as w:
        raw = w.readframes(w.getnframes())
    nsamples = len(raw) // 2

    def read_bits(count):
        pos = positions(nsamples, count * REPEAT)
        out = []
        for i in range(count):
            votes = 0
            for j in range(REPEAT):
                votes += struct.unpack_from("<h", raw, pos[i * REPEAT + j] * 2)[0] & 1
            out.append(1 if votes * 2 > REPEAT else 0)
        return out

    def to_bytes(bits):
        return bytes(int("".join(map(str, bits[i:i + 8])), 2)
                     for i in range(0, len(bits) - 7, 8))

    header = to_bytes(read_bits(96))
    if header[:4] != MAGIC:
        raise SystemExit("no hidden data found")
    length = struct.unpack("<I", header[4:8])[0]
    total_bits = (12 + length) * 8
    packet = to_bytes(read_bits(total_bits))
    payload = packet[8:8 + length]
    crc = struct.unpack("<I", packet[8 + length:12 + length])[0]
    if crc != (zlib.crc32(packet[:8 + length]) & 0xFFFFFFFF):
        raise SystemExit("crc mismatch")
    sys.stdout.write(payload.decode("utf-8"))


if __name__ == "__main__":
    main()
