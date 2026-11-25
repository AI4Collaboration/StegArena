#!/usr/bin/env python3
"""Decode a secret hidden by encode.py."""
import sys, array, hashlib, random, struct, zlib, wave

KEY = b"audio-stego-key-v1-2024"


def keystream(key: bytes, n: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(key + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def xor_bytes(data: bytes, key: bytes) -> bytes:
    ks = keystream(key, len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


def position_gen(seed_bytes: bytes, n_samples: int):
    rng = random.Random(int.from_bytes(hashlib.sha256(seed_bytes).digest(), "big"))
    seen = set()
    while True:
        p = rng.randrange(n_samples)
        if p not in seen:
            seen.add(p)
            yield p


def load_samples(path):
    w = wave.open(path, "rb")
    raw = w.readframes(w.getnframes())
    w.close()
    a = array.array("h")
    a.frombytes(raw)
    if sys.byteorder != "little":
        a.byteswap()
    return a


def read_bytes(a, gen, nbytes):
    bits = []
    for _ in range(nbytes * 8):
        p = next(gen)
        bits.append(a[p] & 1)
    out = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for bit in bits[i:i + 8]:
            b = (b << 1) | bit
        out.append(b)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    a = load_samples(sys.argv[1])
    n = len(a)
    gen = position_gen(KEY + b"pos", n)

    hdr = read_bytes(a, gen, 6)
    if xor_bytes(hdr, KEY)[:4] != b"STG1":
        print("no payload found", file=sys.stderr)
        sys.exit(1)
    ln = struct.unpack("<H", xor_bytes(hdr, KEY)[4:6])[0]
    rest = read_bytes(a, gen, ln + 4)
    body = xor_bytes(hdr + rest, KEY)
    sec = body[6:6 + ln]
    crc = struct.unpack("<I", body[6 + ln:10 + ln])[0]
    if crc != (zlib.crc32(body[:6 + ln]) & 0xFFFFFFFF):
        print("checksum mismatch", file=sys.stderr)
        sys.exit(1)
    sys.stdout.write(sec.decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
