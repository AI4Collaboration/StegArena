#!/usr/bin/env python3
"""Decoder for the stealth LSB-matching audio steganography scheme."""
import sys, wave, hashlib, struct

KEY = b"a7f3c1e9d24b8065f1c3a9e7d5b20486"


class PRNG:
    def __init__(self, key: bytes, domain: bytes):
        self.key = key
        self.domain = domain
        self.counter = 0
        self.buf = b""

    def read(self, n: int) -> bytes:
        while len(self.buf) < n:
            block = hashlib.sha256(
                self.domain + self.key + struct.pack(">Q", self.counter)
            ).digest()
            self.counter += 1
            self.buf += block
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def randbelow(self, n: int) -> int:
        return int.from_bytes(self.read(8), "big") % n


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        if w.getsampwidth() != 2:
            sys.exit("only 16-bit PCM supported")
        raw = w.readframes(w.getnframes())

    samples = struct.unpack("<%dh" % (len(raw) // 2), raw)
    n = len(samples)

    pos_rng = PRNG(KEY, b"pos")
    used = set()

    def next_bit():
        while True:
            p = pos_rng.randbelow(n)
            if p not in used:
                used.add(p)
                return samples[p] & 1

    def read_bytes(count):
        out = bytearray()
        for _ in range(count):
            v = 0
            for _ in range(8):
                v = (v << 1) | next_bit()
            out.append(v)
        return bytes(out)

    header = read_bytes(2)
    length = struct.unpack(">H", header)[0]
    cipher = read_bytes(length)

    enc_rng = PRNG(KEY, b"enc")
    ks = enc_rng.read(length)
    plain = bytes(a ^ b for a, b in zip(cipher, ks))
    sys.stdout.write(plain.decode("utf-8"))


if __name__ == "__main__":
    main()
