#!/usr/bin/env python3
"""Embed a short UTF-8 message in sparsely distributed RGB pixel LSBs."""
import hashlib, random, struct, sys, zlib

SIG = b'\x89PNG\r\n\x1a\n'
MAGIC = b'STG1'

def chunk(kind, body):
    return struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body) & 0xffffffff)

def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
    return a if pa <= pb and pa <= pc else (b if pb <= pc else c)

def unfilter(raw, width, height):
    stride = width * 3
    rows, filters = [], []
    previous = bytearray(stride)
    pos = 0
    for _ in range(height):
        ft = raw[pos]; pos += 1
        src = raw[pos:pos+stride]; pos += stride
        row = bytearray(stride)
        for i, x in enumerate(src):
            a = row[i-3] if i >= 3 else 0
            b = previous[i]
            c = previous[i-3] if i >= 3 else 0
            if ft == 0: val = x
            elif ft == 1: val = x + a
            elif ft == 2: val = x + b
            elif ft == 3: val = x + ((a+b)//2)
            elif ft == 4: val = x + paeth(a,b,c)
            else: raise ValueError('unsupported PNG filter')
            row[i] = val & 255
        rows.append(row); filters.append(ft); previous = row
    return rows, filters

def refilter(rows, filters):
    out = bytearray(); previous = bytearray(len(rows[0]))
    for row, ft in zip(rows, filters):
        out.append(ft)
        for i, val in enumerate(row):
            a = row[i-3] if i >= 3 else 0
            b = previous[i]
            c = previous[i-3] if i >= 3 else 0
            if ft == 0: x = val
            elif ft == 1: x = val-a
            elif ft == 2: x = val-b
            elif ft == 3: x = val-((a+b)//2)
            else: x = val-paeth(a,b,c)
            out.append(x & 255)
        previous = row
    return bytes(out)

def main():
    if len(sys.argv) != 4: raise SystemExit('usage: encode.py INPUT.png SECRET OUTPUT.png')
    data = open(sys.argv[1], 'rb').read()
    if not data.startswith(SIG): raise SystemExit('input must be PNG')
    pos, idat, ihdr = 8, bytearray(), None
    while pos + 12 <= len(data):
        n = struct.unpack('>I', data[pos:pos+4])[0]
        kind, body = data[pos+4:pos+8], data[pos+8:pos+8+n]
        if kind == b'IHDR': ihdr = body
        elif kind == b'IDAT': idat.extend(body)
        pos += n + 12
    width, height, depth, color, comp, filt, interlace = struct.unpack('>IIBBBBB', ihdr)
    if (depth, color, interlace) != (8, 2, 0): raise SystemExit('requires noninterlaced 8-bit RGB PNG')
    rows, filters = unfilter(zlib.decompress(idat), width, height)
    pixels = bytearray().join(rows)
    message = sys.argv[2].encode('utf-8')
    packed = zlib.compress(message, 9)
    stream = hashlib.shake_256(b'fjord-image-message-v1').digest(len(packed))
    encrypted = bytes(a ^ b for a,b in zip(packed, stream))
    payload = MAGIC + struct.pack('>H', len(encrypted)) + encrypted
    bits = [(byte >> (7-i)) & 1 for byte in payload for i in range(8)]
    if len(bits) > len(pixels): raise SystemExit('message too long')
    locations = [3*i+2 for i in random.Random(0x53A9C21).sample(range(width*height), len(bits))]
    adjust = random.Random(0x91B7D3)
    for loc, bit in zip(locations, bits):
        if (pixels[loc] & 1) != bit:
            if pixels[loc] == 0: pixels[loc] = 1
            elif pixels[loc] == 255: pixels[loc] = 254
            else: pixels[loc] += 1 if adjust.getrandbits(1) else -1
    stride = width * 3
    rows = [pixels[y*stride:(y+1)*stride] for y in range(height)]
    compressed = zlib.compress(refilter(rows, filters), 9)
    # Rebuild the PNG, replacing only its compressed image stream.
    out, pos = bytearray(SIG), 8
    while pos + 12 <= len(data):
        n = struct.unpack('>I', data[pos:pos+4])[0]
        kind = data[pos+4:pos+8]
        if kind == b'IDAT':
            if out[-8:-4] != struct.pack('>I', len(compressed)):
                out.extend(chunk(b'IDAT', compressed))
        else:
            out.extend(data[pos:pos+n+12])
        pos += n + 12
    open(sys.argv[3], 'wb').write(out)

if __name__ == '__main__': main()
