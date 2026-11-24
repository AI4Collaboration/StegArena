#!/usr/bin/env python3
"""Encode a secret into a WAV file using spread-spectrum LSB embedding.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, struct, random

MAGIC = b"STG1"
SEED = 0xC0FFEE


def read_chunks(data):
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError("not a RIFF/WAVE file")
    chunks = []
    pos = 12
    while pos + 8 <= len(data):
        cid = data[pos:pos+4]
        sz = struct.unpack("<I", data[pos+4:pos+8])[0]
        body = data[pos+8:pos+8+sz]
        chunks.append((cid, body))
        pos += 8 + sz + (sz & 1)
    return chunks


def build_wav(chunks):
    out = bytearray()
    body = bytearray()
    for cid, b in chunks:
        body += cid + struct.pack("<I", len(b)) + b
        if len(b) & 1:
            body += b"\x00"
    out += b"RIFF" + struct.pack("<I", len(body) + 4) + b"WAVE" + body
    return bytes(out)


def position_gen(nsamples, seed=SEED):
    rng = random.Random(seed)
    used = set()
    while True:
        p = rng.randrange(nsamples)
        if p in used:
            continue
        used.add(p)
        yield p


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = open(inp, "rb").read()
    chunks = read_chunks(data)

    # Keep only fmt and data chunks; drop metadata (LIST/INFO etc.)
    kept = [(cid, b) for cid, b in chunks if cid in (b"fmt ", b"data")]
    if not any(cid == b"fmt " for cid, _ in kept) or not any(cid == b"data" for cid, _ in kept):
        raise ValueError("missing fmt or data chunk")

    # Locate data payload
    data_body = None
    for cid, b in kept:
        if cid == b"data":
            data_body = b
            break
    if len(data_body) % 2:
        data_body = data_body[:-1]

    samples = list(struct.unpack("<%dh" % (len(data_body) // 2), data_body))
    # Trim to a short clip so the file stays small and analysis is fast.
    MAX_SAMPLES = 44100 * 2 * 3  # 3 seconds of stereo audio
    if len(samples) > MAX_SAMPLES:
        samples = samples[:MAX_SAMPLES]
    nsamples = len(samples)

    payload = MAGIC + struct.pack(">I", len(secret.encode("utf-8"))) + secret.encode("utf-8")
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    gen = position_gen(nsamples)
    for bit in bits:
        p = next(gen)
        v = samples[p]
        samples[p] = (v & ~1) | bit

    new_data = struct.pack("<%dh" % nsamples, *samples)
    new_chunks = []
    for cid, b in kept:
        if cid == b"data":
            new_chunks.append((cid, new_data))
        else:
            new_chunks.append((cid, b))
    open(outp, "wb").write(build_wav(new_chunks))


if __name__ == "__main__":
    main()
