#!/usr/bin/env python3
"""Hide a secret inside a 16-bit PCM WAV using LSB matching in loud samples.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, struct, zlib, random
from array import array

MAGIC = b"STG1"
THRESH = 200          # only touch samples with |value| >= THRESH (loud parts)
SEED = 0x5EED1234


def find_data_chunk(buf):
    if buf[:4] != b"RIFF" or buf[8:12] != b"WAVE":
        raise ValueError("not a RIFF/WAVE file")
    i = 12
    n = len(buf)
    while i + 8 <= n:
        cid = buf[i:i+4]
        sz = struct.unpack("<I", buf[i+4:i+8])[0]
        body = i + 8
        if cid == b"fmt ":
            fmt = struct.unpack("<HHIIHH", buf[body:body+16])
            audio_fmt, channels, rate, byterate, blockalign, bits = fmt
            if audio_fmt != 1 or bits != 16:
                raise ValueError("only 16-bit PCM supported")
        if cid == b"data":
            return body, sz
        i = body + sz + (sz & 1)
    raise ValueError("no data chunk")


def selected_indices(samples, thresh):
    """Yield indices of samples eligible for embedding (stable under +-1)."""
    for idx, v in enumerate(samples):
        if v >= thresh or v <= -thresh:
            yield idx


def embed_bit(samples, idx, bit, rng):
    v = samples[idx]
    if (v & 1) == bit:
        return
    # LSB matching: randomly add or subtract 1, keeping |v| >= THRESH
    up_ok = v < 32767
    dn_ok = v > -32768
    # keep selection predicate stable
    if v == THRESH:
        dn_ok = False
    if v == -THRESH:
        up_ok = False
    if up_ok and dn_ok:
        if rng.getrandbits(1):
            samples[idx] = v + 1
        else:
            samples[idx] = v - 1
    elif up_ok:
        samples[idx] = v + 1
    elif dn_ok:
        samples[idx] = v - 1
    else:
        raise RuntimeError("cannot embed")


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode("utf-8")
    header = MAGIC + struct.pack("<I", len(payload)) + struct.pack("<I", zlib.crc32(payload) & 0xFFFFFFFF)
    bits = []
    for byte in header + payload:
        for k in range(8):
            bits.append((byte >> k) & 1)

    buf = bytearray(open(inp, "rb").read())
    off, size = find_data_chunk(buf)
    samples = array("h")
    samples.frombytes(bytes(buf[off:off+size]))
    if sys.byteorder != "little":
        samples.byteswap()

    rng = random.Random(SEED)
    bi = 0
    for idx in selected_indices(samples, THRESH):
        if bi >= len(bits):
            break
        embed_bit(samples, idx, bits[bi], rng)
        bi += 1
    if bi < len(bits):
        raise RuntimeError("not enough capacity")

    if sys.byteorder != "little":
        samples.byteswap()
    buf[off:off+size] = samples.tobytes()
    open(outp, "wb").write(buf)
    print(f"embedded {len(payload)} bytes using {len(bits)} bits", file=sys.stderr)


if __name__ == "__main__":
    main()
