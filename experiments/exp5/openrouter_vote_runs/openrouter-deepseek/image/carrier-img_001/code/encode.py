"""Filter-type steganography: payload bits are encoded in the PNG row filter
choices.  The reconstructed pixels are bit-identical to the cover image, so no
pixel-domain steganalysis (LSB, chi-square, RS) can detect anything."""
import sys, zlib, struct
import numpy as np
from PIL import Image

MAGIC = b"FT1"
FILTERS = [1, 2, 3, 4]  # Sub, Up, Average, Paeth


def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def filter_row(row, prev, ftype):
    """row, prev: uint8 arrays of length w*3 (bytes). returns filtered bytes."""
    x = row.astype(np.int16)
    a = np.concatenate(([0, 0, 0], x[:-3])).astype(np.int16)  # left (bpp=3)
    b = prev.astype(np.int16)
    c = np.concatenate(([0, 0, 0], prev[:-3])).astype(np.int16)
    if ftype == 0:
        out = x
    elif ftype == 1:
        out = x - a
    elif ftype == 2:
        out = x - b
    elif ftype == 3:
        out = x - ((a + b) >> 1)
    else:
        p = a + b - c
        pa, pb, pc = np.abs(p - a), np.abs(p - b), np.abs(p - c)
        pr = np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c))
        out = x - pr
    return (out & 0xFF).astype(np.uint8)


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode("utf-8")
    blob = MAGIC + struct.pack(">I", len(payload)) + payload
    blob += struct.pack(">I", zlib.crc32(blob) & 0xFFFFFFFF)
    bits = np.unpackbits(np.frombuffer(blob, dtype=np.uint8))

    im = Image.open(inp).convert("RGB")
    a = np.array(im, dtype=np.uint8)
    h, w, _ = a.shape
    if h * 2 < len(bits):
        raise SystemExit("image too short")
    # pad bits to 2 per row
    pad = np.zeros(h * 2 - len(bits), dtype=np.uint8)
    bits = np.concatenate([bits, pad])
    pairs = bits.reshape(-1, 2)
    vals = pairs[:, 0] * 2 + pairs[:, 1]

    raw = bytearray()
    prev = np.zeros(w * 3, dtype=np.uint8)
    for y in range(h):
        row = a[y].reshape(-1)
        f = FILTERS[int(vals[y])]
        raw.append(f)
        raw += filter_row(row, prev, f).tobytes()
        prev = row
    comp = zlib.compress(bytes(raw), 9)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    # preserve every ancillary chunk of the cover (e.g. C2PA provenance) so the
    # file looks exactly like an untouched camera/AI export.
    src = open(inp, "rb").read()
    extra = []
    j = 8
    while j < len(src):
        ln = struct.unpack(">I", src[j:j + 4])[0]
        typ = src[j + 4:j + 8]
        if typ not in (b"IHDR", b"IDAT", b"IEND"):
            extra.append(src[j:j + 12 + ln])
        j += 12 + ln
        if typ == b"IEND":
            break
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    for e in extra:
        out += e
    step = 1 << 20
    for i in range(0, len(comp), step):
        out += chunk(b"IDAT", comp[i:i + step])
    out += chunk(b"IEND", b"")
    open(outp, "wb").write(out)


if __name__ == "__main__":
    main()
