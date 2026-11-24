#!/usr/bin/env python3
"""Encode a secret into a 16-bit PCM WAV using sparse LSB matching.

The secret bits are placed at pseudorandom sample positions derived from a
fixed key.  Only a few hundred samples out of millions are touched, and each
touched sample is changed by at most +/-1, so the audio is statistically
indistinguishable from the carrier.
"""
import sys
import struct
import hashlib
from array import array

KEY = b"stegarena/exp5/audio/sparse-lsb-matching/v1/9f3c2a7e5b1d4086"

MASK = (1 << 64) - 1


class RNG:
    """Deterministic SplitMix64 stream."""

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

    def next_bit(self) -> int:
        return self.next_u64() & 1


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


def main():
    if len(sys.argv) != 4:
        sys.stderr.write("usage: encode.py <input.wav> <secret> <output.wav>\n")
        return 2
    in_path, secret, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    raw = bytearray(open(in_path, "rb").read())
    data_off, data_len, channels, rate, bits = parse_wav(bytes(raw))

    samples = array("h")
    samples.frombytes(bytes(raw[data_off:data_off + data_len]))
    if sys.byteorder != "little":
        samples.byteswap()

    payload = secret.encode("utf-8")
    if len(payload) > 65535:
        raise ValueError("secret too long")
    header = b"STG1" + struct.pack("<H", len(payload))
    n = len(samples)
    if (len(header) + len(payload)) * 8 > n:
        raise ValueError("carrier too small")

    hdr_rng = RNG(KEY + b"/header-positions")
    pay_rng = RNG(KEY + b"/payload-positions")
    dir_rng = RNG(KEY + b"/direction")

    def embed(stream, rng):
        bits_list = []
        for byte in stream:
            for k in range(8):
                bits_list.append((byte >> k) & 1)
        pos = positions(n, len(bits_list), rng)
        for p, bit in zip(pos, bits_list):
            s = samples[p]
            if (s & 1) == bit:
                continue
            if s == 32767:
                s -= 1
            elif s == -32768:
                s += 1
            elif dir_rng.next_bit():
                s += 1
            else:
                s -= 1
            samples[p] = s

    embed(header, hdr_rng)
    embed(payload, pay_rng)

    if sys.byteorder != "little":
        samples.byteswap()
    raw[data_off:data_off + data_len] = samples.tobytes()
    with open(out_path, "wb") as f:
        f.write(raw)
    return 0


if __name__ == "__main__":
    sys.exit(main())
