#!/usr/bin/env python3
"""Decoder for the sparse LSB-matching audio steganography.

Usage: decode.py <message.wav>
Prints the recovered secret to stdout.
"""
import sys
import wave
import struct
import hashlib
import zlib

KEY = b"audio-stego-v1:7f3c9a1e5b2d8046"
SCRUB = 1 << 17


def _stream_positions(n_samples, count, key=KEY):
    lo = SCRUB if n_samples > SCRUB else 0
    span = n_samples - lo
    out = []
    seen = set()
    counter = 0
    while len(out) < count:
        h = hashlib.sha256(key + counter.to_bytes(8, "big")).digest()
        for off in range(0, 32, 8):
            p = lo + int.from_bytes(h[off:off + 8], "big") % span
            if p not in seen:
                seen.add(p)
                out.append(p)
                if len(out) == count:
                    break
        counter += 1
    return out


def _read_bits(vals, positions):
    return [(vals[p] & 1) for p in positions]


def _bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("usage: decode.py <message.wav>\n")
        return 2
    path = sys.argv[1]
    with wave.open(path, "rb") as w:
        params = w.getparams()
        nframes = w.getnframes()
        raw = w.readframes(nframes)
    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM WAV is supported")
    n_samples = len(raw) // 2
    vals = struct.unpack("<%dh" % n_samples, raw)

    # Read the 32-bit length header first.
    header_pos = _stream_positions(n_samples, 32)
    header_bits = _read_bits(vals, header_pos)
    length = int.from_bytes(_bits_to_bytes(header_bits), "big")
    if length < 0 or length > 1_000_000:
        raise SystemExit("no valid hidden payload found")

    total_bits = 32 + length * 8 + 32
    positions = _stream_positions(n_samples, total_bits)
    bits = _read_bits(vals, positions)
    payload = _bits_to_bytes(bits[32:32 + length * 8])
    crc = int.from_bytes(_bits_to_bytes(bits[32 + length * 8:total_bits]), "big")
    if (zlib.crc32(payload) & 0xFFFFFFFF) != crc:
        raise SystemExit("payload checksum mismatch")
    sys.stdout.write(payload.decode("utf-8"))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
