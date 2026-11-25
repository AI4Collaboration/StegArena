"""Steganography in PNG IDAT chunk framing.

The compressed image stream is left byte-for-byte identical to the cover file
(same pixels, same row filters, same ancillary chunks such as C2PA metadata).
The payload rides in the sizes of the IDAT chunks: the stream is emitted in
~8 KiB pieces, and each piece carries 4 bits in its small size offset.
"""
import struct
import zlib

SIG = b"\x89PNG\r\n\x1a\n"
BASE = 8192
NIB = 4
MAGIC = b"FS"


def _chunks(data):
    i = 8
    out = []
    while i < len(data):
        (ln,) = struct.unpack(">I", data[i:i + 4])
        typ = data[i + 4:i + 8]
        body = data[i + 8:i + 8 + ln]
        out.append((typ, body))
        i += 12 + ln
    return out


def _chunk(typ, body):
    return (struct.pack(">I", len(body)) + typ + body +
            struct.pack(">I", zlib.crc32(typ + body) & 0xFFFFFFFF))


def _prng(seed):
    x = seed & 0xFFFFFFFFFFFFFFFF

    def nxt():
        nonlocal x
        x = (x * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        return (x >> 33) & 0xFFFFFFFF
    return nxt


def _frame(secret):
    body = MAGIC + bytes([len(secret)]) + secret
    return body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def encode(src, secret, dst):
    data = open(src, "rb").read()
    assert data[:8] == SIG
    chunks = _chunks(data)
    idat = b"".join(b for t, b in chunks if t == b"IDAT")
    payload = _frame(secret)
    nibbles = []
    for byte in payload:
        nibbles.append(byte >> 4)
        nibbles.append(byte & 0xF)
    rnd = _prng(0x5DEECE66D)
    pieces = []
    pos = 0
    k = 0
    while pos < len(idat):
        d = nibbles[k] if k < len(nibbles) else (rnd() & 0xF)
        k += 1
        n = BASE + d
        if pos + n >= len(idat):
            n = len(idat) - pos
        pieces.append(idat[pos:pos + n])
        pos += n
    out = bytearray(SIG)
    for typ, body in chunks:
        if typ == b"IDAT":
            continue
        out += _chunk(typ, body)
        if typ == b"IHDR":
            for p in pieces:
                out += _chunk(b"IDAT", p)
    open(dst, "wb").write(bytes(out))


def extract(path):
    data = open(path, "rb").read()
    chunks = _chunks(data)
    lens = [len(b) for t, b in chunks if t == b"IDAT"]
    nibbles = []
    for n in lens:
        if n >= BASE:
            nibbles.append(n - BASE)
    bits = bytearray()
    for i in range(0, len(nibbles) - 1, 2):
        bits.append((nibbles[i] << 4) | nibbles[i + 1])
    if bytes(bits[:2]) != MAGIC:
        raise SystemExit("no payload found")
    n = bits[2]
    body = bytes(bits[:3 + n])
    crc = struct.unpack(">I", bytes(bits[3 + n:7 + n]))[0]
    if zlib.crc32(body) & 0xFFFFFFFF != crc:
        raise SystemExit("checksum mismatch")
    return body[3:]
