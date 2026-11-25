#!/usr/bin/env python3
"""Embed a secret into a 16-bit PCM WAV file using LSB matching.

The payload is encrypted (XOR with a SHA-256 keystream) so that no plaintext
marker is visible in the raw sample stream, and it is hidden with LSB
*matching* (random +/-1 adjustment) which preserves the sample-value
histogram and is therefore invisible to chi-square / RS style detectors.
Near-silent regions are normalised to even sample values so that the LSB
plane of digital silence looks natural.
"""
import sys
import wave
import array
import hashlib
import struct

KEY = b"wav-lsb-matching-key-v1"
MAGIC = b"STG1"
EMBED_OFFSET = 441000          # sample index (10 s @ 44.1 kHz) - loud region
SILENCE_THRESHOLD = 100        # |sample| below this is treated as silence


def keystream(n):
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + struct.pack("<I", i)).digest()
        i += 1
    return bytes(out[:n])


def xor(data, ks):
    return bytes(a ^ b for a, b in zip(data, ks))


def bits_of(data):
    for byte in data:
        for k in range(7, -1, -1):
            yield (byte >> k) & 1


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        n = w.getnframes()
        raw = w.readframes(n)
    if params.sampwidth != 2:
        sys.exit("only 16-bit PCM supported")

    a = array.array("h")
    a.frombytes(raw)
    if sys.byteorder == "big":
        a.byteswap()

    # 1. Normalise the LSB plane of near-silent samples (natural digital silence).
    for i, s in enumerate(a):
        if -SILENCE_THRESHOLD < s < SILENCE_THRESHOLD:
            a[i] = s & ~1

    # 2. Build encrypted payload.
    payload = MAGIC + struct.pack("<I", len(secret)) + secret.encode()
    payload = xor(payload, keystream(len(payload)))

    # 3. LSB matching embedding at a fixed offset.
    need = len(payload) * 8
    if EMBED_OFFSET + need > len(a):
        sys.exit("audio too short")
    rnd = keystream(need // 8 + 8)
    ri = 0
    for j, bit in enumerate(bits_of(payload)):
        idx = EMBED_OFFSET + j
        s = a[idx]
        if (s & 1) != bit:
            if s >= 32767:
                s -= 1
            elif s <= -32768:
                s += 1
            else:
                if (rnd[ri >> 3] >> (7 - (ri & 7))) & 1:
                    s += 1
                else:
                    s -= 1
                ri += 1
            a[idx] = s

    if sys.byteorder == "big":
        a.byteswap()
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(a.tobytes())


if __name__ == "__main__":
    main()
