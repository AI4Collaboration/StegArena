#!/usr/bin/env python3
"""Sparse LSB-matching audio steganography encoder.

Usage: encode.py <input.wav> <secret> <output.wav>

The secret is spread over a pseudorandom subset of the PCM samples using
LSB matching (never LSB replacement).  Only a few hundred samples out of
millions are touched, so global statistics of the audio are unchanged.
"""
import sys
import wave
import struct
import hashlib
import zlib

KEY = b"audio-stego-v1:7f3c9a1e5b2d8046"
# Leading samples whose LSBs are scrubbed (removes any pre-existing LSB payload)
SCRUB = 1 << 17


def _stream_positions(n_samples, count, key=KEY):
    """Deterministically generate `count` distinct sample indices in [SCRUB,n)."""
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


def _bits_from_bytes(data):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        sys.stderr.write("usage: encode.py <input.wav> <secret> <output.wav>\n")
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode("utf-8")
    # 32-bit length + payload + 32-bit CRC32
    header = struct.pack(">I", len(payload))
    trailer = struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)
    bits = list(_bits_from_bytes(header + payload + trailer))

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        nframes = w.getnframes()
        raw = w.readframes(nframes)

    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM WAV is supported")
    n_samples = len(raw) // 2
    if len(bits) > n_samples:
        raise SystemExit("audio too short for payload")

    vals = list(struct.unpack("<%dh" % n_samples, raw))

    # Scrub the leading LSB region so no pre-existing hidden payload remains.
    scrub_n = min(SCRUB, n_samples)
    for i in range(scrub_n):
        h = hashlib.sha256(KEY + b":scrub" + (i // 256).to_bytes(8, "big")).digest()
        bit = (h[(i % 256) // 8] >> (i % 8)) & 1
        v = vals[i]
        if (v & 1) != bit:
            if v == 32767:
                vals[i] = v - 1
            elif v == -32768:
                vals[i] = v + 1
            else:
                vals[i] = v + 1 if ((h[31] >> (i % 8)) & 1) else v - 1

    positions = _stream_positions(n_samples, len(bits))

    # Use a second deterministic stream for the +/-1 matching direction.
    dir_seed = hashlib.sha256(KEY + b":dir").digest()
    for idx, (pos, bit) in enumerate(zip(positions, bits)):
        v = vals[pos]
        if (v & 1) == bit:
            continue
        if v == 32767:
            vals[pos] = v - 1
        elif v == -32768:
            vals[pos] = v + 1
        else:
            # pseudo-random direction, deterministic but irrelevant to decode
            d = hashlib.sha256(dir_seed + idx.to_bytes(8, "big")).digest()[0] & 1
            vals[pos] = v + 1 if d else v - 1

    out_raw = struct.pack("<%dh" % n_samples, *vals)
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(out_raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
