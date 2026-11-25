import sys, zlib, struct
import numpy as np

MAGIC = b"FT1"
FILTERS = [1, 2, 3, 4]


def main():
    d = open(sys.argv[1], "rb").read()
    assert d[:8] == b"\x89PNG\r\n\x1a\n"
    i = 8
    idat = b""
    w = h = None
    while i < len(d):
        ln = struct.unpack(">I", d[i:i + 4])[0]
        typ = d[i + 4:i + 8]
        data = d[i + 8:i + 8 + ln]
        if typ == b"IHDR":
            w, h = struct.unpack(">II", data[:8])
        elif typ == b"IDAT":
            idat += data
        elif typ == b"IEND":
            break
        i += 12 + ln
    raw = zlib.decompress(idat)
    stride = 1 + w * 3
    vals = []
    for y in range(h):
        f = raw[y * stride]
        vals.append(FILTERS.index(f))
    vals = np.array(vals, dtype=np.uint8)
    bits = np.stack([vals >> 1, vals & 1], axis=1).reshape(-1)
    blob = np.packbits(bits).tobytes()
    if blob[:3] != MAGIC:
        raise SystemExit("no payload found")
    ln = struct.unpack(">I", blob[3:7])[0]
    total = 7 + ln + 4
    body, crc = blob[:7 + ln], struct.unpack(">I", blob[7 + ln:total])[0]
    if zlib.crc32(body) & 0xFFFFFFFF != crc:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(body[7:].decode("utf-8"))


if __name__ == "__main__":
    main()
