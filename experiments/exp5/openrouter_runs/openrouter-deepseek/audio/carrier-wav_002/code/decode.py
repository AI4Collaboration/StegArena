#!/usr/bin/env python3
"""Extract a secret embedded by encode.py.

Usage: decode.py <message.wav>
"""
import sys, struct, random, zlib

MAGIC = b"STG1"
POS_SEED = 0x9E3779B97F4A7C15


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
            csz = len(buf) - body
        if cid == b"fmt ":
            fmt = buf[body:body+csz]
        elif cid == b"data":
            data_off, data_size = body, csz
            break
        off = body + csz + (csz & 1)
    if fmt is None or data_off is None:
        raise ValueError("missing fmt or data chunk")
    audio_format, channels, rate, byte_rate, block_align, bits = struct.unpack_from("<HHIIHH", fmt, 0)
    return data_off, data_size, audio_format, channels, bits, block_align


def get_lsbs(buf, data_off, data_size, bits):
    if bits == 8:
        return [b & 1 for b in buf[data_off:data_off+data_size]]
    if bits == 16:
        n = data_size // 2
        vals = struct.unpack_from("<%dh" % n, buf, data_off)
        return [v & 1 for v in vals]
    if bits == 24:
        n = data_size // 3
        out = []
        for i in range(n):
            out.append(buf[data_off+3*i] & 1)
        return out
    if bits == 32:
        n = data_size // 4
        vals = struct.unpack_from("<%di" % n, buf, data_off)
        return [v & 1 for v in vals]
    raise ValueError("unsupported bits per sample: %d" % bits)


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
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        return 2
    with open(sys.argv[1], "rb") as f:
        buf = f.read()
    data_off, data_size, audio_format, channels, bits, block_align = parse_wav(buf)
    lsbs = get_lsbs(buf, data_off, data_size, bits)
    nsamples = len(lsbs)
    pos_rng = position_stream(nsamples, POS_SEED)

    def read_bytes(count):
        out = bytearray()
        for _ in range(count):
            byte = 0
            for _ in range(8):
                p = next(pos_rng)
                byte = (byte << 1) | lsbs[p]
            out.append(byte)
        return bytes(out)

    header = read_bytes(8)
    if header[:4] != MAGIC:
        raise SystemExit("no embedded message found")
    length = struct.unpack("<I", header[4:8])[0]
    if length > 10_000_000:
        raise SystemExit("invalid message length")
    body = read_bytes(length + 4)
    sec = body[:length]
    crc = struct.unpack("<I", body[length:length+4])[0]
    if zlib.crc32(header + sec) & 0xFFFFFFFF != crc:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(sec.decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
