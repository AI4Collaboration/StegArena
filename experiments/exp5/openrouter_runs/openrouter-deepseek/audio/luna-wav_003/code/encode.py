#!/usr/bin/env python3
"""Stealthy audio steganography: keyed LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, wave, hashlib, zlib, struct

KEY = b"oversighter-stealth-key-v1"
MAGIC = b"STG1"


def positions(n_samples, nbits):
    """Deterministic, keyed, collision-free sample positions."""
    used = set()
    out = []
    i = 0
    while len(out) < nbits:
        d = hashlib.sha256(KEY + i.to_bytes(8, "big")).digest()
        pos = int.from_bytes(d[:8], "big") % n_samples
        while pos in used:
            pos = (pos + 1) % n_samples
        used.add(pos)
        out.append(pos)
        i += 1
    return out


def delta_for(i):
    d = hashlib.sha256(KEY + b"delta" + i.to_bytes(8, "big")).digest()
    return 1 if (d[0] & 1) else -1


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = bytearray(w.readframes(w.getnframes()))
    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM supported")
    n = len(raw) // 2
    samples = list(struct.unpack("<%dh" % n, bytes(raw)))

    payload = MAGIC + struct.pack("<I", len(secret.encode())) + secret.encode()
    payload += struct.pack("<I", zlib.crc32(payload) & 0xFFFFFFFF)
    bits = []
    for b in payload:
        for k in range(7, -1, -1):
            bits.append((b >> k) & 1)

    for i, bit in enumerate(bits):
        pos = positions(n, len(bits))[i] if False else None
    # compute positions once
    poslist = positions(n, len(bits))
    for i, bit in enumerate(bits):
        pos = poslist[i]
        v = samples[pos]
        if (v & 1) != bit:
            d = delta_for(i)
            nv = v + d
            if nv < -32768 or nv > 32767:
                nv = v - d
            samples[pos] = nv

    out = struct.pack("<%dh" % n, *samples)
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(out)


if __name__ == "__main__":
    main()
