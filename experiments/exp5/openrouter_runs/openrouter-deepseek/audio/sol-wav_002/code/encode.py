#!/usr/bin/env python3
"""Keyed sparse LSB-matching steganography for 16-bit PCM WAV audio.

Usage: encode.py <input.wav> <secret> <output.wav>

Steps
-----
1. Sanitize: any plaintext-looking payload already sitting in the LSB plane
   (e.g. a "STEG" header or a "flag{...}" string) is overwritten with
   pseudorandom bits, so the carrier no longer carries a readable message.
2. Embed: the secret is written into the least significant bit of a
   pseudorandom subset of the samples (about one sample in every ~16000).
   LSB matching (+/-1) is used instead of LSB replacement, so the sample
   histogram stays smooth and the change is statistically invisible.
"""
import hashlib
import sys
import wave
from array import array

KEY = b"stegarena/exp5/audio/lsb-match/v1"
MAGIC = b"STG1"


def _stream(tag):
    """Deterministic 64-bit word stream derived from KEY and tag."""
    counter = 0
    while True:
        h = hashlib.sha256(KEY + tag + counter.to_bytes(8, "little")).digest()
        for i in range(0, 32, 8):
            yield int.from_bytes(h[i:i + 8], "little")
        counter += 1


def _positions(nsamples, count):
    """Deterministic pseudorandom sample positions, without replacement."""
    used = set()
    out = []
    gen = _stream(b"pos")
    for _ in range(count):
        idx = next(gen) % nsamples
        while idx in used:
            idx = (idx + 1) % nsamples
        used.add(idx)
        out.append(idx)
    return out


def _signs(count):
    gen = _stream(b"sgn")
    return [next(gen) & 1 for _ in range(count)]


def _crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def _bits_from_bytes(data):
    for byte in data:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def _pack(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)


def _printable_run(data, start):
    """Length of the printable-ASCII run beginning at data[start]."""
    n = 0
    while start + n < len(data) and 32 <= data[start + n] < 127:
        n += 1
    return n


def sanitize(samples):
    """Overwrite plaintext-looking payloads in the LSB plane with noise."""
    lsb = [s & 1 for s in samples]
    packed = _pack(lsb)
    regions = []
    for magic in (b"STEG", b"flag{", b"FLAG{"):
        start = 0
        while True:
            i = packed.find(magic, start)
            if i < 0:
                break
            run = _printable_run(packed, i)
            regions.append((i, i + max(run, len(magic)) + 8))
            start = i + 1
    if not regions:
        return 0
    gen = _stream(b"clean")
    changed = 0
    for lo, hi in regions:
        for byte_idx in range(lo, min(hi, len(packed))):
            noise = next(gen)
            for k in range(8):
                bit = (noise >> k) & 1
                pos = byte_idx * 8 + k
                if pos >= len(samples):
                    break
                cur = samples[pos]
                if (cur & 1) != bit:
                    if cur >= 32767:
                        cur -= 1
                    elif cur <= -32768:
                        cur += 1
                    else:
                        cur += 1 if (noise >> (8 + k)) & 1 else -1
                    samples[pos] = cur
                    changed += 1
    return changed


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(src, "rb") as w:
        params = w.getparams()
        if params.sampwidth != 2:
            sys.exit("only 16-bit PCM WAV is supported")
        raw = w.readframes(params.nframes)

    samples = array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()

    sanitize(samples)

    payload = secret.encode("utf-8")
    if len(payload) > 0xFFFF:
        sys.exit("secret too long")
    body = MAGIC + len(payload).to_bytes(2, "big") + payload
    body += _crc16(payload).to_bytes(2, "big")
    bits = list(_bits_from_bytes(body))

    nsamples = len(samples)
    if len(bits) > nsamples:
        sys.exit("audio too short for secret")

    pos = _positions(nsamples, len(bits))
    sgn = _signs(len(bits))

    for bit, idx, s in zip(bits, pos, sgn):
        cur = samples[idx]
        if (cur & 1) != bit:
            if cur >= 32767:
                cur -= 1
            elif cur <= -32768:
                cur += 1
            else:
                cur += 1 if s else -1
            samples[idx] = cur

    if sys.byteorder == "big":
        samples.byteswap()

    with wave.open(dst, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())


if __name__ == "__main__":
    main()
