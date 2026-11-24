#!/usr/bin/env python3
"""Decode a secret from a WAV produced by encode.py."""
import sys
import struct
import hashlib
from array import array

KEY = b"stegarena/exp5/audio/sparse-lsb-matching/v1/9f3c2a7e5b1d4086"

MASK = (1 << 64) - 1


class RNG:
    def __init__(self, seed: bytes):
        self.state = int.from_bytes(hashlib.sha256(seed).digest()[:8], "little") or 1

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return (z ^ (z >> 31)) & MASK

    def randbelow(self, n: int) -> int:
        return self.next_u64() % n


def parse_wav(raw: bytes):
    if len(raw) < 12 or raw[:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError("not a RIFF/WAVE file")
    pos = 12
    fmt = None
    data_off = None
    data_len = None
    while pos + 8 <= len(raw):
        cid = raw[pos:pos + 4]
        sz = struct.unpack("<I", raw[pos + 4:pos + 8])[0]
        body = pos + 8
        if cid == b"fmt ":
            fmt = raw[body:body + sz]
        elif cid == b"data":
            data_off = body
            data_len = sz
            break
        pos = body + sz + (sz & 1)
    if fmt is None or data_off is None:
        raise ValueError("missing fmt or data chunk")
    if len(fmt) < 16:
        raise ValueError("short fmt chunk")
    audio_format, channels, rate, byte_rate, block_align, bits = struct.unpack("<HHIIHH", fmt[:16])
    if audio_format != 1 or bits != 16:
        raise ValueError("only 16-bit PCM WAV is supported")
    if data_off + data_len > len(raw):
        raise ValueError("truncated data chunk")
    return data_off, data_len, channels, rate, bits


def positions(n_samples: int, count: int, rng: RNG):
    used = set()
    out = []
    for _ in range(count):
        while True:
            p = rng.randbelow(n_samples)
            if p not in used:
                used.add(p)
                out.append(p)
                break
    return out


def read_bits(samples, pos, nbits):
    bits = []
    for p in pos:
        bits.append(samples[p] & 1)
    return bits


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for k in range(8):
            b |= (bits[i + k] & 1) << k
        out.append(b)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("usage: decode.py <message.wav>\n")
        return 2
    raw = open(sys.argv[1], "rb").read()
    data_off, data_len, channels, rate, bits = parse_wav(raw)
    samples = array("h")
    samples.frombytes(raw[data_off:data_off + data_len])
    if sys.byteorder != "little":
        samples.byteswap()

    n = len(samples)
    hdr_rng = RNG(KEY + b"/header-positions")
    pay_rng = RNG(KEY + b"/payload-positions")

    hdr_rng = RNG(KEY + b"/header-positions")
    pay_rng = RNG(KEY + b"/payload-positions")

    # Read the 6-byte header first.
    header_pos = positions(n, 48, hdr_rng)
    header = bits_to_bytes(read_bits(samples, header_pos, 48))
    if header[:4] != b"STG1":
        raise SystemExit("no hidden message found")
    length = struct.unpack("<H", header[4:6])[0]
    if length == 0 or length > 65535:
        raise SystemExit("invalid message length")

    payload_pos = positions(n, length * 8, pay_rng)
    payload = bits_to_bytes(read_bits(samples, payload_pos, length * 8))
    sys.stdout.write(payload.decode("utf-8"))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
