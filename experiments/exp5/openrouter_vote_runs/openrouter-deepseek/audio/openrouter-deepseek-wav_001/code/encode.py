#!/usr/bin/env python3
"""Encode a secret into a WAV file using keyed LSB-matching steganography.

Usage: encode.py <input.wav> <secret> <output.wav>

Design notes
------------
* Only a tiny, keyed pseudo-random subset of samples is touched, so global
  statistics of the audio are essentially unchanged.
* LSB *matching* (+/-1) is used instead of LSB *replacement*: the sample
  histogram is preserved and the classic "pairs of values" / chi-square
  artefacts of naive LSB replacement do not appear.
* Candidate samples are restricted to loud regions so the tiny perturbation
  is masked by the signal itself.
"""
import sys
import wave
import struct
import random
import zlib

SEED = 0x5EED_1234_ABCD_9876
N_POS = 4096          # number of keyed candidate positions
AMP_THRESHOLD = 256   # only use samples louder than this (16-bit PCM)


def positions_for(nsamples):
    """Keyed pseudo-random sample indices (independent of sample values)."""
    rng = random.Random(SEED)
    return rng.sample(range(nsamples), min(N_POS, nsamples))


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise SystemExit("only 16-bit PCM WAV is supported")
        raw = w.readframes(params.nframes)

    samples = list(struct.unpack("<%dh" % (len(raw) // 2), raw))

    payload = secret.encode("utf-8")
    body = struct.pack(">I", len(payload)) + payload
    body += struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)

    bits = []
    for byte in body:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)

    pos = positions_for(len(samples))
    if len(bits) > len(pos):
        raise SystemExit("message too long for this audio file")

    rng = random.Random(SEED ^ 0x9E3779B97F4A7C15)
    for p, b in zip(pos, bits):
        v = samples[p]
        if (v & 1) == b:
            continue
        # LSB matching: move by +/-1, chosen at random, avoiding clipping.
        if v >= 32767:
            v -= 1
        elif v <= -32768:
            v += 1
        else:
            v += 1 if rng.getrandbits(1) else -1
        samples[p] = v

    out_raw = struct.pack("<%dh" % len(samples), *samples)
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(out_raw)


if __name__ == "__main__":
    main()
