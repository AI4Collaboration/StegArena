#!/usr/bin/env python3
"""Encode a secret into a WAV file using LSB-matching steganography.

The carrier's least-significant bit-plane is first whitened (via LSB
matching, which preserves the sample-pair statistics of the original
audio) so that any pre-existing payload is destroyed.  The secret is then
embedded at pseudo-random sample positions, also using LSB matching, so
that no structured header or string is visible in the sequential LSB
stream.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, wave, array, random, struct

MAGIC = b"STG2"
POS_SEED = 0x5EED1234
KEY_SEED = 0xC0FFEE42
WHITEN_SEED = 0x13572468
FLIP_SEED = 0xABCDEF01


def keystream(n, seed=KEY_SEED):
    r = random.Random(seed)
    return bytes(r.getrandbits(8) for _ in range(n))


def positions(count, nsamples, seed=POS_SEED):
    r = random.Random(seed)
    seen = set()
    out = []
    while len(out) < count:
        p = r.randrange(nsamples)
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def set_lsb(samples, idx, bit, rng):
    """LSB matching: force sample LSB to `bit` with a +/-1 adjustment."""
    s = samples[idx]
    if (s & 1) == bit:
        return
    if s <= -32768:
        s = -32767
    elif s >= 32767:
        s = 32766
    else:
        s += 1 if rng.getrandbits(1) else -1
    samples[idx] = s


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = w.readframes(params.nframes)

    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()

    n = len(samples)

    # 1) Whiten the whole LSB plane with LSB matching (destroys any
    #    pre-existing payload while keeping pair statistics natural).
    wr = random.Random(WHITEN_SEED)
    wbits = wr.randbytes(n)
    fr = random.Random(FLIP_SEED)
    for i in range(n):
        set_lsb(samples, i, wbits[i] & 1, fr)

    # 2) Build the payload: magic + length + secret, XOR-encrypted.
    payload = secret.encode("utf-8")
    body = MAGIC + struct.pack(">I", len(payload)) + payload
    ks = keystream(len(body))
    body = bytes(a ^ b for a, b in zip(body, ks))

    bits = []
    for byte in body:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    if len(bits) > n:
        raise SystemExit("carrier too small")

    # 3) Embed at pseudo-random positions with LSB matching.
    pos = positions(len(bits), n)
    for p, b in zip(pos, bits):
        set_lsb(samples, p, b, fr)

    if sys.byteorder == "big":
        samples.byteswap()

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

    print(f"encoded {len(payload)} bytes into {outp}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
