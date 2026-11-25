#!/usr/bin/env python3
"""Recover a secret hidden by encode.py (per-scanline PNG filter types)."""
import sys, zlib, struct

MAGIC = b"FLT1"


def main():
    d = open(sys.argv[1], "rb").read()
    assert d[:8] == b"\x89PNG\r\n\x1a\n", "not a png"
    i = 8
    idat = []
    ihdr = None
    while i < len(d):
        ln = struct.unpack(">I", d[i:i + 4])[0]
        typ = d[i + 4:i + 8]
        data = d[i + 8:i + 8 + ln]
        if typ == b"IHDR":
            ihdr = data
        elif typ == b"IDAT":
            idat.append(data)
        elif typ == b"IEND":
            break
        i += 12 + ln
    w, h, bd, ct, comp, filt, inter = struct.unpack(">IIBBBBB", ihdr)
    assert bd == 8 and inter == 0 and ct in (2, 6), (bd, ct, inter)
    ch = 3 if ct == 2 else 4
    raw = zlib.decompress(b"".join(idat))
    stride = w * ch
    pos = 0
    bits = []
    for y in range(h):
        ft = raw[pos]
        pos += 1 + stride
        bits.append(1 if ft == 4 else 0)
    data = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        data.append(v)
    if bytes(data[:4]) != MAGIC:
        raise SystemExit("no hidden message found")
    ln = struct.unpack(">I", bytes(data[4:8]))[0]
    sys.stdout.write(bytes(data[8:8 + ln]).decode() + "\n")


if __name__ == "__main__":
    main()
