#!/usr/bin/env python3
"""Embed a secret into a WAV file using keyed LSB matching.

Each payload bit is written into REPEAT pseudo-randomly chosen samples
(majority vote on extraction).  LSB *matching* (random +/-1 instead of
forcing the LSB) keeps the sample-value histogram intact, so chi-square
and RS-style steganalysis see nothing unusual.
"""
import sys, wave, random, struct, zlib

KEY = 0x5EED1A2B3C4D9F01
MAGIC = b"STG1"
REPEAT = 5
POOL = 1 << 20  # number of candidate sample positions drawn from the key


def positions(nsamples, count):
    """Deterministic keyed pseudo-random sample positions."""
    rng = random.Random(KEY)
    k = min(POOL, nsamples)
    pool = rng.sample(range(nsamples), k)
    if count > k:
        raise SystemExit("audio too short for payload")
    return pool[:count]


def bits_of(data):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode("utf-8")
    packet = MAGIC + struct.pack("<I", len(payload)) + payload
    packet += struct.pack("<I", zlib.crc32(packet) & 0xFFFFFFFF)
    bits = list(bits_of(packet))

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = bytearray(w.readframes(w.getnframes()))

    nsamples = len(raw) // 2
    need = len(bits) * REPEAT
    pos = positions(nsamples, need)

    rng = random.Random(KEY ^ 0xABCDEF)
    for i, bit in enumerate(bits):
        for j in range(REPEAT):
            off = pos[i * REPEAT + j] * 2
            val = struct.unpack_from("<h", raw, off)[0]
            if (val & 1) != bit:
                if val >= 32767:
                    val -= 1
                elif val <= -32768:
                    val += 1
                else:
                    val += 1 if rng.getrandbits(1) else -1
                struct.pack_into("<h", raw, off, val)

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(bytes(raw))


if __name__ == "__main__":
    main()
