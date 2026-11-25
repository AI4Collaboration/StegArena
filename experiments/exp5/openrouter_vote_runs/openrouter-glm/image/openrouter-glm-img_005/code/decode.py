import sys, zlib, struct

def main():
    data = open(sys.argv[1],'rb').read()
    pos = 8
    idat = b''
    w = None
    while pos < len(data):
        ln, = struct.unpack('>I', data[pos:pos+4])
        typ = data[pos+4:pos+8]
        if typ == b'IHDR':
            w, = struct.unpack('>I', data[pos+8:pos+12])
        if typ == b'IDAT': idat += data[pos+8:pos+8+ln]
        pos += 12+ln
    raw = zlib.decompress(idat)
    stride = w*3+1
    nrows = len(raw)//stride
    fts = [raw[y*stride] for y in range(nrows)]
    bits = ''.join('1' if f==1 else '0' for f in fts[1:])
    length = int(bits[:32],2)
    comp = bytearray()
    for i in range(32, 32+length*8, 8):
        comp.append(int(bits[i:i+8],2))
    print(zlib.decompress(bytes(comp)).decode())

main()
