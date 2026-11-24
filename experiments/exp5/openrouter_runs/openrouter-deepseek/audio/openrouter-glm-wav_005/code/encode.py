#!/usr/bin/env python3
"""Hide a secret inside a 16-bit PCM WAV file using keyed LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, wave, hashlib, struct, zlib

KEY = b"oversighter-steg-v1"
COPIES = 3
MAGIC = b"STG1"
MAX_SECONDS = 3


def positions(n_samples, count, salt):
    """Deterministic, keyed pseudo-random distinct sample positions."""
    out = []
    seen = set()
    i = 0
    while len(out) < count:
        h = hashlib.sha256(KEY + salt + i.to_bytes(8, "big")).digest()
        p = int.from_bytes(h[:8], "big") % n_samples
        i += 1
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def payload_bits(secret: bytes):
    body = MAGIC + struct.pack(">I", len(secret)) + secret
    body += struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    bits = []
    for byte in body:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    return bits


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    inp, secret_s, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    secret = secret_s.encode()

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        # keep the output compact (at most MAX_SECONDS of audio) so that the
        # file stays easy to handle while remaining a natural-sounding clip
        max_frames = int(params.framerate * MAX_SECONDS)
        nframes = min(w.getnframes(), max_frames)
        frames = bytearray(w.readframes(nframes))
    if params.sampwidth != 2:
        sys.exit("only 16-bit PCM supported")

    n_samples = len(frames) // 2
    bits = payload_bits(secret)
    need = len(bits) * COPIES
    if need > n_samples:
        sys.exit("file too small")

    # deterministic pseudo-random +/-1 choice for LSB matching
    rnd = hashlib.sha256(KEY + b"sign").digest()
    ri = 0

    for c in range(COPIES):
        salt = b"copy" + bytes([c])
        pos = positions(n_samples, len(bits), salt)
        for p, b in zip(pos, bits):
            off = p * 2
            x = frames[off] | (frames[off + 1] << 8)
            if x >= 32768:
                x -= 65536
            if (x & 1) != b:
                # LSB matching: move by +/-1, avoiding clipping
                if x >= 32767:
                    x -= 1
                elif x <= -32768:
                    x += 1
                else:
                    s = rnd[ri % len(rnd)] & 1
                    ri += 1
                    x = x + 1 if s else x - 1
                if x < 0:
                    x += 65536
                frames[off] = x & 0xFF
                frames[off + 1] = (x >> 8) & 0xFF

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(bytes(frames))


if __name__ == "__main__":
    main()
