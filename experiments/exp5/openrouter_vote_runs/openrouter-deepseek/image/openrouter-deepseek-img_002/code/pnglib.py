"""Minimal dependency-free PNG reader/writer (8-bit RGB/RGBA/gray, non-interlaced)."""
import struct
import zlib


def read_png(path):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos = 8
    idat = bytearray()
    w = h = bitdepth = colortype = interlace = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, bitdepth, colortype, comp, filt, interlace = struct.unpack(">IIBBBBB", chunk)
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
    if bitdepth != 8 or interlace != 0:
        raise ValueError("unsupported PNG (need 8-bit, non-interlaced)")
    channels = {0: 1, 2: 3, 4: 2, 6: 4}[colortype]
    raw = zlib.decompress(bytes(idat))
    stride = w * channels
    out = bytearray(h * stride)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        f = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if f == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        elif f != 0:
            raise ValueError("bad filter %d" % f)
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return w, h, channels, out


def _filter_rows(w, h, channels, pixels):
    stride = w * channels
    raw = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = pixels[y * stride:(y + 1) * stride]
        best = None
        for f in range(5):
            out = bytearray(stride)
            if f == 0:
                out[:] = line
            elif f == 1:
                for i in range(stride):
                    a = line[i - channels] if i >= channels else 0
                    out[i] = (line[i] - a) & 0xFF
            elif f == 2:
                for i in range(stride):
                    out[i] = (line[i] - prev[i]) & 0xFF
            elif f == 3:
                for i in range(stride):
                    a = line[i - channels] if i >= channels else 0
                    out[i] = (line[i] - ((a + prev[i]) >> 1)) & 0xFF
            else:
                for i in range(stride):
                    a = line[i - channels] if i >= channels else 0
                    b = prev[i]
                    c = prev[i - channels] if i >= channels else 0
                    pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                    pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                    out[i] = (line[i] - pr) & 0xFF
            score = sum(v if v < 128 else 256 - v for v in out)
            if best is None or score < best[0]:
                best = (score, f, out)
        raw.append(best[1])
        raw += best[2]
        prev = line
    return bytes(raw)


def write_png(path, w, h, channels, pixels):
    colortype = {1: 0, 2: 4, 3: 2, 4: 6}[channels]
    raw = _filter_rows(w, h, channels, pixels)

    def chunk(ctype, payload):
        return (struct.pack(">I", len(payload)) + ctype + payload
                + struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", w, h, 8, colortype, 0, 0, 0)
    comp = zlib.compress(raw, 9)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        for i in range(0, len(comp), 65536):
            f.write(chunk(b"IDAT", comp[i:i + 65536]))
        f.write(chunk(b"IEND", b""))
