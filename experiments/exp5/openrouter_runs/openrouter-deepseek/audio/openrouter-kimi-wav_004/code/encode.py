#!/usr/bin/env python3
"""Embed a secret into a WAV file using sparse LSB matching.

Only a tiny, pseudorandomly chosen subset of samples is touched (each by +/-1),
so global statistics of the audio are essentially unchanged.
"""
import sys, struct, random, zlib

MAGIC = b"STG1"
SEED = 0x5EED1234
REP = 3  # repetitions per bit


def find_data_chunk(buf):
    assert buf[:4] == b"RIFF" and buf[8:12] == b"WAVE", "not a RIFF/WAVE file"
    i = 12
    while i + 8 <= len(buf):
        cid = buf[i:i + 4]
        sz = struct.unpack("<I", buf[i + 4:i + 8])[0]
        if cid == b"data":
            return i + 8, sz
        i += 8 + sz + (sz & 1)
    raise ValueError("no data chunk")


def pos_stream(nsamples):
    """Deterministic stream of distinct sample indices, independent of count."""
    rng = random.Random(SEED)
    seen = set()
    while True:
        p = rng.randrange(nsamples)
        if p in seen:
            continue
        seen.add(p)
        yield p


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    buf = bytearray(open(inp, "rb").read())
    off, size = find_data_chunk(buf)
    nsamples = size // 2
    payload = secret.encode("utf-8")
    frame = MAGIC + struct.pack("<H", len(payload)) + payload
    frame += struct.pack("<I", zlib.crc32(frame) & 0xFFFFFFFF)
    bits = [(b >> k) & 1 for b in frame for k in range(7, -1, -1)]
    need = len(bits) * REP
    if need > nsamples:
        raise SystemExit("audio too short")
    gen = pos_stream(nsamples)
    rng = random.Random(SEED ^ 0xA5A5A5A5)
    for j, bit in enumerate(bits):
        for _ in range(REP):
            p = next(gen)
            o = off + 2 * p
            v = struct.unpack_from("<h", buf, o)[0]
            if (v & 1) == bit:
                continue
            if v == 32767:
                d = -1
            elif v == -32768:
                d = 1
            else:
                d = 1 if rng.getrandbits(1) else -1
            struct.pack_into("<h", buf, o, v + d)
    open(outp, "wb").write(buf)


if __name__ == "__main__":
    main()
