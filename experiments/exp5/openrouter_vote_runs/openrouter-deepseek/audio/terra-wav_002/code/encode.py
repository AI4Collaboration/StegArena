#!/usr/bin/env python3
"""Sparse keyed LSB-matching steganography for 16-bit PCM WAV files.

The payload is spread over a pseudorandom subset of the samples (a few
hundred bits out of millions), so the statistical footprint is negligible.
Any pre-existing LSB payload in the first samples is scrubbed first.
"""
import sys, wave, array
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from stegolib import (pack_payload, bits_of, positions, _stream)

SANITIZE_SAMPLES = 16384  # scrub any pre-existing LSB payload near the start


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM WAV supported")

    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder == 'big':
        samples.byteswap()
    N = len(samples)

    # 1) Scrub pre-existing LSB payload: replace early LSBs with fresh random bits.
    s = min(SANITIZE_SAMPLES, N)
    sb = _stream(b'san', (s + 7) // 8)
    for i in range(s):
        bit = (sb[i >> 3] >> (7 - (i & 7))) & 1
        samples[i] = (samples[i] & ~1) | bit

    # 2) Embed our payload with LSB matching at pseudorandom positions.
    payload = pack_payload(secret.encode('utf-8'))
    bits = list(bits_of(payload))
    pos = positions(b'pos', len(bits), N)
    dirs = _stream(b'dir', (len(bits) + 7) // 8)
    for idx, (p, bit) in enumerate(zip(pos, bits)):
        v = samples[p]
        if (v & 1) != bit:
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            else:
                d = (dirs[idx >> 3] >> (7 - (idx & 7))) & 1
                v += 1 if d else -1
            samples[p] = v

    if sys.byteorder == 'big':
        samples.byteswap()
    with wave.open(outp, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())
    return 0


if __name__ == '__main__':
    sys.exit(main())
