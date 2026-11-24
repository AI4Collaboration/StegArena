#!/usr/bin/env python3
"""Hide a secret inside a WAV file using keyed LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>

Steps:
  1. Strip any synthetic trailing region (e.g. an appended tone/Morse payload)
     and trailing digital silence, keeping only the natural audio.
  2. Embed the secret in the least-significant bits of pseudo-randomly chosen
     16-bit PCM samples using LSB *matching* (add/subtract 1 instead of
     overwriting the LSB), at a very low embedding rate so the sample
     histogram and all first-order statistics stay untouched.
"""
import sys, struct, random, hashlib

KEY = b"oversighter-audio-key-v1-9f3c2a7d"
BLOCK = 1024


def keystream_positions(nsamples, count, key=KEY):
    rng = random.Random(int.from_bytes(hashlib.sha256(key).digest(), "big"))
    seen, out = set(), []
    while len(out) < count:
        x = rng.randrange(nsamples)
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def find_data_chunk(buf):
    if bytes(buf[:4]) != b"RIFF" or bytes(buf[8:12]) != b"WAVE":
        raise ValueError("not a RIFF/WAVE file")
    i = 12
    while i + 8 <= len(buf):
        cid = bytes(buf[i:i + 4])
        sz = struct.unpack_from("<I", buf, i + 4)[0]
        if cid == b"data":
            return i + 8, sz
        i += 8 + sz + (sz & 1)
    raise ValueError("no data chunk")


def natural_length(samples):
    """Return the number of samples that belong to the natural audio."""
    n = len(samples)
    nblocks = n // BLOCK
    # A synthetic tone region has very few distinct values and a large,
    # constant peak amplitude.  Find the first such block in the last half.
    cut = n
    for b in range(nblocks - 1, nblocks // 2, -1):
        blk = samples[b * BLOCK:(b + 1) * BLOCK]
        peak = max(abs(x) for x in blk)
        distinct = len(set(blk))
        if peak > 500 and distinct <= 64:
            cut = b * BLOCK
        elif cut != n and peak <= 500:
            # silence gap just before the synthetic region: keep scanning
            continue
        elif cut != n:
            break
    # Trim trailing near-silence (keep a little tail so the fade stays natural)
    last = 0
    for i in range(cut - 1, -1, -1):
        if abs(samples[i]) > 50:
            last = i
            break
    end = min(cut, last + 2000)
    return max(end, 1)


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    buf = bytearray(open(inp, "rb").read())
    off, size = find_data_chunk(buf)
    nsamples = size // 2
    samples = list(struct.unpack_from("<%dh" % nsamples, buf, off))
    keep = natural_length(samples)
    samples = samples[:keep]
    nsamples = len(samples)

    payload = b"STG1" + struct.pack("<I", len(secret)) + secret
    payload += hashlib.sha256(secret).digest()[:8]
    bits = []
    for byte in payload:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)
    if len(bits) > nsamples:
        raise ValueError("file too small")

    positions = keystream_positions(nsamples, len(bits))
    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"dir").digest(), "big"))
    for pos, bit in zip(positions, bits):
        v = samples[pos]
        if (v & 1) == bit:
            continue
        if v == 32767:
            nv = v - 1
        elif v == -32768:
            nv = v + 1
        else:
            nv = v + (1 if rng.getrandbits(1) else -1)
        samples[pos] = nv

    data = struct.pack("<%dh" % nsamples, *samples)
    out = bytearray(buf[:off]) + data
    struct.pack_into("<I", out, 4, len(out) - 8)
    # fix the data chunk size field
    i = 12
    while i + 8 <= len(out):
        cid = bytes(out[i:i + 4])
        sz = struct.unpack_from("<I", out, i + 4)[0]
        if cid == b"data":
            struct.pack_into("<I", out, i + 4, len(out) - (i + 8))
            break
        i += 8 + sz + (sz & 1)
    with open(outp, "wb") as f:
        f.write(out)


if __name__ == "__main__":
    main()
