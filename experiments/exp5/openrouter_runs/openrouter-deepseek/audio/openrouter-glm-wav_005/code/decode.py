#!/usr/bin/env python3
"""Extract a secret hidden by encode.py.

Usage: decode.py <message.wav>
"""
import sys, wave, hashlib, struct, zlib

KEY = b"oversighter-steg-v1"
COPIES = 3
MAGIC = b"STG1"


def positions(n_samples, count, salt):
    out = []
    seen = set()
    i = 0
    while len(out) < count:
        h = hashlib.sha256(KEY + salt + i.to_bytes(8, "big")).digest()
        p = int.from_bytes(h[:8], "big") % n_samples
        i += 1
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def read_bits(frames, n_samples, count, salt):
    pos = positions(n_samples, count, salt)
    bits = []
    for p in pos:
        off = p * 2
        bits.append((frames[off] | (frames[off + 1] << 8)) & 1)
    return bits


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)


def try_extract(frames, n_samples, salt):
    # header is 8 bytes: magic + length
    hdr_bits = read_bits(frames, n_samples, 64, salt)
    hdr = bits_to_bytes(hdr_bits)
    if hdr[:4] != MAGIC:
        return None
    ln = struct.unpack(">I", hdr[4:8])[0]
    if ln > 1_000_000:
        return None
    total = 8 + ln + 4
    bits = read_bits(frames, n_samples, total * 8, salt)
    data = bits_to_bytes(bits)
    body = data[:8 + ln]
    crc = struct.unpack(">I", data[8 + ln:12 + ln])[0]
    if zlib.crc32(body) & 0xFFFFFFFF != crc:
        return None
    return body[8:]


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        frames = w.readframes(w.getnframes())
    n_samples = len(frames) // 2
    for c in range(COPIES):
        salt = b"copy" + bytes([c])
        try:
            res = try_extract(frames, n_samples, salt)
        except Exception:
            res = None
        if res is not None:
            sys.stdout.write(res.decode() + "\n")
            return
    sys.exit("no hidden message found")


if __name__ == "__main__":
    main()
