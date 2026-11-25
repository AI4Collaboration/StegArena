import sys, zlib, struct
data = open(sys.argv[1],'rb').read()
pos = 8
chunks = []
while pos < len(data):
    ln = struct.unpack('>I', data[pos:pos+4])[0]
    typ = data[pos+4:pos+8]
    body = data[pos+8:pos+8+ln]
    chunks.append((typ, body))
    pos += 12+ln
idat = b''.join(b for t,b in chunks if t==b'IDAT')
raw = zlib.decompress(idat)
w,h = struct.unpack('>II', chunks[0][1][:8])
bd = chunks[0][1][8]; ct = chunks[0][1][9]
bpp = {0:1,2:3,3:1,4:2,6:4}[ct]*(bd//8)
stride = w*bpp
bits = ''
row = 0
p = 0
while p < len(raw):
    if p == row*(stride+1):
        row += 1; p += 1; continue
    bits += str(raw[p] & 1)
    p += 1
    if len(bits) >= 32:
        ln = struct.unpack('>I', bytes(int(bits[i:i+8],2) for i in range(0,32,8)))[0]
        if len(bits) >= 32 + ln*8:
            sec = bytes(int(bits[i:i+8],2) for i in range(32, 32+ln*8, 8))
            sys.stdout.write(sec.decode())
            print()
            break
