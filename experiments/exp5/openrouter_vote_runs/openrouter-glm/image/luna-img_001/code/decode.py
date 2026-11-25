import sys, struct, zlib

def main():
    buf = open(sys.argv[1], "rb").read()
    assert buf[:8] == b"\x89PNG\r\n\x1a\n"
    pos = 8
    idat = b""
    while pos < len(buf):
        ln = struct.unpack(">I", buf[pos:pos+4])[0]
        tag = buf[pos+4:pos+8]
        data = buf[pos+8:pos+8+ln]
        if tag == b"IDAT":
            idat += data
        pos += 12 + ln
    raw = zlib.decompress(idat)
    # need stride: parse IHDR
    pos = 8
    while pos < len(buf):
        ln = struct.unpack(">I", buf[pos:pos+4])[0]
        tag = buf[pos+4:pos+8]
        if tag == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", buf[pos+8:pos+18])
            break
        pos += 12 + ln
    nch = {2:3, 6:4, 0:1, 4:2}[ct]
    stride = w * nch
    ftypes = [raw[y*(stride+1)] for y in range(h)]
    bits = [ftypes[y] & 1 for y in range(64)]
    hdr = bytearray()
    for i in range(0, 64, 8):
        v = 0
        for b in bits[i:i+8]:
            v = (v << 1) | b
        hdr.append(v)
    hdr = bytes(hdr)
    assert hdr[:4] == b"STG1", "bad magic"
    n = int.from_bytes(hdr[4:8], "big")
    bits = [ftypes[y] & 1 for y in range(64 + n*8)]
    data = bytearray()
    for i in range(64, len(bits), 8):
        v = 0
        for b in bits[i:i+8]:
            v = (v << 1) | b
        data.append(v)
    print(data.decode("utf-8"))

main()
