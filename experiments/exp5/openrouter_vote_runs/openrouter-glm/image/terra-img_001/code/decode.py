import sys, zlib, struct

def main():
    f = sys.argv[1]
    b = open(f,'rb').read()
    assert b[:8] == b'\x89PNG\r\n\x1a\n'
    pos = 8
    idat = b''
    while pos < len(b):
        ln = struct.unpack('>I', b[pos:pos+4])[0]
        tag = b[pos+4:pos+8]
        data = b[pos+8:pos+8+ln]
        if tag == b'IDAT':
            idat += data
        pos += 12 + ln
    raw = zlib.decompress(idat)
    # find IHDR for row length
    w = struct.unpack('>I', b[16:20])[0]
    rowlen = w*3 + 1
    bits = []
    i = 0
    while i < len(raw) and len(bits) < 32:
        bits.append(raw[i] & 1)
        i += rowlen
    n = 0
    for x in bits: n = (n<<1) | x
    bits = []
    while i < len(raw) and len(bits) < 8*n:
        bits.append(raw[i] & 1)
        i += rowlen
    out = bytearray()
    for k in range(0, len(bits), 8):
        v = 0
        for x in bits[k:k+8]: v = (v<<1) | x
        out.append(v)
    print(out.decode())

main()
