import sys, struct, zlib
from PIL import Image

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert("RGB")
    w, h = im.size
    raw = im.tobytes()
    stride = w * 3
    data = secret.encode("utf-8")
    payload = b"STG1" + len(data).to_bytes(4, "big") + data
    bits = []
    for b in payload:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    if len(bits) > h:
        raise SystemExit("image too short")
    # filter type per scanline encodes one bit: 0 -> bit0, 1 -> bit1
    out = bytearray()
    for y in range(h):
        ftype = bits[y] if y < len(bits) else 0
        out.append(ftype)
        row = raw[y*stride:(y+1)*stride]
        if ftype == 1:  # Sub filter
            prev = bytearray(row)
            for i in range(3, stride):
                prev[i] = (row[i] - row[i-3]) & 0xFF
            out.extend(prev)
        else:
            out.extend(row)
    idat = zlib.compress(bytes(out), 9)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    open(outp, "wb").write(png)

main()
