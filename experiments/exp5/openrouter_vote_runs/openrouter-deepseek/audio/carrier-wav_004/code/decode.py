#!/usr/bin/env python3
"""Extract the whitened payload hidden by encode.py."""
import sys, wave, array, hashlib, struct, zlib

KEY = b"steg-key-2026-11-25-9a6cd6986bcd83ff"
MAGIC = b"STG1"


def keystream(n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + struct.pack("<Q", ctr)).digest()
        ctr += 1
    return bytes(out[:n])


def positions(total, count):
    out = []
    seen = set()
    ctr = 0
    while len(out) < count:
        h = hashlib.sha256(KEY + b"pos" + struct.pack("<Q", ctr)).digest()
        ctr += 1
        for off in (0, 8, 16, 24):
            v = int.from_bytes(h[off:off + 8], "little")
            p = v % total
            if p not in seen:
                seen.add(p)
                out.append(p)
                if len(out) == count:
                    break
    return out


def read_bits(samples, nbits):
    return [samples[p] & 1 for p in positions(len(samples), nbits)]


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v |= bits[i + j] << j
        out.append(v)
    return bytes(out)


def main():
    with wave.open(sys.argv[1], "rb") as w:
        raw = w.readframes(w.getnframes())
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()

    header = bits_to_bytes(read_bits(samples, 64))
    header = bytes(a ^ b for a, b in zip(header, keystream(8)))
    if header[:4] != MAGIC:
        raise SystemExit("no hidden payload found")
    length = struct.unpack("<I", header[4:8])[0]
    if length > 1_000_000:
        raise SystemExit("corrupt payload length")
    total_bits = 64 + length * 8 + 32
    data = bits_to_bytes(read_bits(samples, total_bits))
    plain = bytes(a ^ b for a, b in zip(data, keystream(len(data))))
    payload = plain[: 8 + length]
    crc = struct.unpack("<I", plain[8 + length : 8 + length + 4])[0]
    if crc != (zlib.crc32(payload) & 0xFFFFFFFF):
        raise SystemExit("checksum mismatch")
    sys.stdout.write(payload[8:].decode())


if __name__ == "__main__":
    main()
