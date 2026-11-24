#!/usr/bin/env python3
"""Embed a secret into a WAV file using randomized LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, os, struct, random, zlib

MAGIC = b"STG1"
POS_SEED = 0x9E3779B97F4A7C15
DELTA_SEED = 0xD1B54A32D192ED03


def parse_wav(buf):
    if len(buf) < 12 or buf[0:4] != b"RIFF" or buf[8:12] != b"WAVE":
        raise ValueError("not a RIFF/WAVE file")
    off = 12
    fmt = None
    data_off = data_size = None
    while off + 8 <= len(buf):
        cid = buf[off:off+4]
        csz = struct.unpack_from("<I", buf, off+4)[0]
        body = off + 8
        if body + csz > len(buf):
            # tolerate truncated final chunk
            csz = len(buf) - body
        if cid == b"fmt ":
            fmt = buf[body:body+csz]
        elif cid == b"data":
            data_off, data_size = body, csz
            break
        off = body + csz + (csz & 1)
    if fmt is None or data_off is None:
        raise ValueError("missing fmt or data chunk")
    if len(fmt) < 16:
        raise ValueError("bad fmt chunk")
    audio_format, channels, rate, byte_rate, block_align, bits = struct.unpack_from("<HHIIHH", fmt, 0)
    return data_off, data_size, audio_format, channels, bits, block_align


def get_samples(buf, data_off, data_size, bits):
    """Return list of integer sample values and a function to write them back."""
    if bits == 8:
        vals = list(buf[data_off:data_off+data_size])
        def put(vals, out):
            for i, v in enumerate(vals):
                out[data_off+i] = v & 0xFF
        return vals, put
    if bits == 16:
        n = data_size // 2
        vals = list(struct.unpack_from("<%dh" % n, buf, data_off))
        def put(vals, out):
            struct.pack_into("<%dh" % len(vals), out, data_off, *vals)
        return vals, put
    if bits == 24:
        n = data_size // 3
        vals = []
        for i in range(n):
            b = buf[data_off+3*i:data_off+3*i+3]
            v = b[0] | (b[1] << 8) | (b[2] << 16)
            if v & 0x800000:
                v -= 0x1000000
            vals.append(v)
        def put(vals, out):
            for i, v in enumerate(vals):
                u = v & 0xFFFFFF
                out[data_off+3*i] = u & 0xFF
                out[data_off+3*i+1] = (u >> 8) & 0xFF
                out[data_off+3*i+2] = (u >> 16) & 0xFF
        return vals, put
    if bits == 32:
        n = data_size // 4
        vals = list(struct.unpack_from("<%di" % n, buf, data_off))
        def put(vals, out):
            struct.pack_into("<%di" % len(vals), out, data_off, *vals)
        return vals, put
    raise ValueError("unsupported bits per sample: %d" % bits)


def bytes_to_bits(data):
    for byte in data:
        for k in range(7, -1, -1):
            yield (byte >> k) & 1


def position_stream(nsamples, seed):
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
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(inp, "rb") as f:
        buf = bytearray(f.read())
    data_off, data_size, audio_format, channels, bits, block_align = parse_wav(buf)
    vals, put = get_samples(buf, data_off, data_size, bits)
    nsamples = len(vals)
    if nsamples < 1024:
        raise ValueError("audio too short")

    sec = secret.encode("utf-8")
    payload = MAGIC + struct.pack("<I", len(sec)) + sec
    payload += struct.pack("<I", zlib.crc32(payload) & 0xFFFFFFFF)
    bits_list = list(bytes_to_bits(payload))

    pos_rng = position_stream(nsamples, POS_SEED)
    delta_rng = random.Random(DELTA_SEED)
    lo = -(1 << (bits - 1))
    hi = (1 << (bits - 1)) - 1
    for bit in bits_list:
        p = next(pos_rng)
        v = vals[p]
        if (v & 1) != bit:
            if v <= lo:
                v += 1
            elif v >= hi:
                v -= 1
            else:
                v += 1 if delta_rng.getrandbits(1) else -1
            vals[p] = v
    put(vals, buf)
    with open(outp, "wb") as f:
        f.write(buf)
    return 0


if __name__ == "__main__":
    sys.exit(main())
