#!/usr/bin/env python3
"""Hide a secret in a WAV file using keyed LSB matching.

LSB matching (a.k.a. +/-1 embedding) modifies a sample by at most one step and
only when its parity does not already match the payload bit.  The direction of
the change is chosen at random, which keeps the sample histogram (and hence
chi-square / RS style detectors) essentially unchanged.  Payload bits are
placed at pseudo-random positions derived from a fixed key and the payload is
XOR-scrambled with a keyed keystream, so no plaintext structure is exposed.
"""
import sys, wave, random, struct

KEY = 0x5EED1234
MAGIC = b"WX"


def keystream(n, key=KEY):
    rng = random.Random(key ^ 0xA5A5A5A5)
    return bytes(rng.randrange(256) for _ in range(n))


def positions(n, count, key=KEY):
    rng = random.Random(key)
    seen = set()
    out = []
    while len(out) < count:
        i = rng.randrange(n)
        if i not in seen:
            seen.add(i)
            out.append(i)
    return out


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    msg = secret.encode()
    payload = MAGIC + struct.pack("<I", len(msg)) + msg
    ks = keystream(len(payload))
    payload = bytes(a ^ b for a, b in zip(payload, ks))
    bits = []
    for byte in payload:
        for b in range(8):
            bits.append((byte >> b) & 1)

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = bytearray(w.readframes(w.getnframes()))

    nsamples = len(raw) // 2
    if len(bits) > nsamples:
        sys.exit("audio too short for payload")
    idxs = positions(nsamples, len(bits))
    rng = random.Random(KEY ^ 0x1234567)
    for bit, i in zip(bits, idxs):
        off = 2 * i
        v = raw[off] | (raw[off + 1] << 8)
        if v & 1 != bit:
            if v == 0:
                v = 1
            elif v == 65535:
                v = 65534
            elif rng.getrandbits(1):
                v += 1
            else:
                v -= 1
        raw[off] = v & 0xFF
        raw[off + 1] = (v >> 8) & 0xFF

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(bytes(raw))


if __name__ == "__main__":
    main()
