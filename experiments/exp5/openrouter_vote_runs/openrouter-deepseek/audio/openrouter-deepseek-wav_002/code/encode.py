#!/usr/bin/env python3
"""Hide a secret inside a WAV file using keyed LSB-matching spread over all samples."""
import sys, wave, struct, random

SEED = 0x5EED_1234_ABCD_9876
MAGIC = b"STG1"


def keystream(n, seed):
    r = random.Random(seed ^ 0x9E3779B97F4A7C15)
    return bytes(r.getrandbits(8) for _ in range(n))


def positions(nsamples, count, seed):
    r = random.Random(seed)
    seen = set()
    out = []
    while len(out) < count:
        i = r.randrange(nsamples)
        if i in seen:
            continue
        seen.add(i)
        out.append(i)
    return out


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode("utf-8")
    body = MAGIC + struct.pack("<I", len(payload)) + payload
    ks = keystream(len(body), SEED)
    bits = []
    for byte, k in zip(body, ks):
        v = byte ^ k
        for b in range(7, -1, -1):
            bits.append((v >> b) & 1)

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())

    n = len(raw) // 2
    samples = list(struct.unpack("<%dh" % n, raw[: n * 2]))

    r = random.Random(SEED ^ 0xDEADBEEF)
    for idx, bit in zip(positions(n, len(bits), SEED), bits):
        s = samples[idx]
        if (s & 1) == bit:
            continue
        # LSB matching: randomly add or subtract 1, avoiding clipping
        if s >= 32767:
            s -= 1
        elif s <= -32768:
            s += 1
        elif r.getrandbits(1):
            s += 1
        else:
            s -= 1
        samples[idx] = s

    out = struct.pack("<%dh" % n, *samples) + raw[n * 2:]
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(out)


if __name__ == "__main__":
    main()
