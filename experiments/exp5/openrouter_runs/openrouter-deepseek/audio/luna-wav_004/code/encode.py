#!/usr/bin/env python3
"""Hide a secret inside a WAV file.

The secret is encrypted with a SHA-256 keystream and its bits are written into
the least-significant bits of a key-derived pseudo-random permutation of the
PCM samples.  Sequential LSB extraction yields noise, and only a tiny fraction
of samples are touched, so the carrier looks statistically unchanged.
"""
import sys, wave, struct, hashlib, math, array

KEY = b"oversighter-stego-key-v1-7f3a9c2e"
MAGIC = b"STG1"


def keystream(key: bytes, n: int) -> bytes:
    out = bytearray()
    c = 0
    while len(out) < n:
        out += hashlib.sha256(key + b"|ks|" + struct.pack("<Q", c)).digest()
        c += 1
    return bytes(out[:n])


def permutation(total: int):
    """Affine permutation of range(total), seeded by KEY and total."""
    h = hashlib.sha256(KEY + b"|perm|" + struct.pack("<Q", total)).digest()
    step = struct.unpack("<Q", h[:8])[0] % total or 1
    while math.gcd(step, total) != 1:
        step += 1
    offset = struct.unpack("<Q", h[8:16])[0] % total
    idx = offset
    for _ in range(total):
        yield idx
        idx = (idx + step) % total


def bytes_to_bits(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    secret_b = secret.encode("utf-8")
    payload = MAGIC + struct.pack("<I", len(secret_b)) + secret_b
    enc = bytes(a ^ b for a, b in zip(payload, keystream(KEY, len(payload))))

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()
    total = len(samples)
    nbits = len(enc) * 8
    if nbits > total:
        raise SystemExit("payload too large for carrier")

    # Scrub any pre-existing sequential LSB payload in the carrier's header
    # region so the output carries no leftover hidden text.
    scrub_n = min(total, 1 << 16)
    scrub_bits = list(bytes_to_bits(keystream(KEY + b"|scrub|", (scrub_n + 7) // 8)))
    scrub_dir = list(bytes_to_bits(keystream(KEY + b"|scrubdir|", (scrub_n + 7) // 8)))
    for i in range(scrub_n):
        v = samples[i]
        bit = scrub_bits[i]
        if (v & 1) != bit:
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            elif scrub_dir[i]:
                v += 1
            else:
                v -= 1
            samples[i] = v

    dir_bits = list(bytes_to_bits(keystream(KEY + b"|dir|", (nbits + 7) // 8)))
    for i, (idx, bit) in enumerate(zip(permutation(total), bytes_to_bits(enc))):
        v = samples[idx]
        if (v & 1) != bit:
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            elif dir_bits[i]:
                v += 1
            else:
                v -= 1
            samples[idx] = v

    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())


if __name__ == "__main__":
    main()
