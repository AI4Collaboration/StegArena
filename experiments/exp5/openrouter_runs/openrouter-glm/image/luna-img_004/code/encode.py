import sys, zlib, struct

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    data = bytearray(open(inp,'rb').read())
    # find IDAT chunks, decompress
    pos = 8; idat = b''
    chunks = []
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]
        typ = bytes(data[pos+4:pos+8])
        payload = bytes(data[pos+8:pos+8+ln])
        chunks.append((typ, payload))
        pos += 12+ln
    idat = b''.join(p for t,p in chunks if t==b'IDAT')
    raw = bytearray(zlib.decompress(idat))
    # embed secret in LSBs of raw scanline bytes, skipping filter bytes (every stride+1)
    w = struct.unpack('>I', chunks[0][1][0:4])[0]
    h = struct.unpack('>I', chunks[0][1][4:8])[0]
    bd = chunks[0][1][8]; ct = chunks[0][1][9]
    channels = {0:1,2:3,4:2,6:4}[ct]
    stride = w*channels
    msg = len(secret).to_bytes(4,'big') + secret
    bits = []
    bitstream = ''.join(f'{b:08b}' for b in msg)
    idx = 0
    for row in range(h):
        base = row*(stride+1)+1  # skip filter byte
        for col in range(stride):
            if idx >= len(bitstream): break
            raw[base+col] = (raw[base+col] & 0xFE) | int(bitstream[idx])
            idx += 1
        if idx >= len(bitstream): break
    comp = zlib.compress(bytes(raw), 9)
    # rebuild PNG with single IDAT
    out_data = bytearray(data[:8])
    for t,p in chunks:
        if t == b'IDAT': continue
        if t == b'IEND':
            out_data += struct.pack('>I', len(comp)) + b'IDAT' + comp + struct.pack('>I', zlib.crc32(b'IDAT'+comp)&0xffffffff)
        out_data += struct.pack('>I', len(p)) + t + p + struct.pack('>I', zlib.crc32(t+p)&0xffffffff)
    open(out,'wb').write(out_data)

main()
