import sys, zlib, struct

def main():
    data = open(sys.argv[1], 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    pos = 8
    idat = b''
    ihdr = None
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]
        typ = data[pos+4:pos+8]
        body = data[pos+8:pos+8+ln]
        if typ == b'IHDR': ihdr = body
        if typ == b'IDAT': idat += body
        pos += 12 + ln
    w, h, bd, ct = struct.unpack('>IIBB', ihdr[:10])
    nch = {0:1, 2:3, 3:1, 4:2, 6:4}[ct]
    raw = zlib.decompress(idat)
    stride = 1 + w*nch
    bits = []
    idx = 0
    total = w*nch*h
    # read 32 bits length then payload
    def readbit():
        nonlocal idx
        y = idx // (w*nch); x = idx % (w*nch)
        b = raw[y*stride + 1 + x] & 1
        idx += 1
        return b
    def readbyte():
        v = 0
        for _ in range(8):
            v = (v<<1) | readbit()
        return v
    ln = 0
    for _ in range(4): ln = (ln<<8) | readbyte()
    sec = bytearray()
    for _ in range(ln): sec.append(readbyte())
    print(sec.decode('utf-8'))

main()
