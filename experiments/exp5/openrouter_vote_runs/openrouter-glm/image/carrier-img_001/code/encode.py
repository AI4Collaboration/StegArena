import sys, zlib, struct
src, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
data = open(src,'rb').read()
# parse chunks
pos = 8
chunks = []
while pos < len(data):
    ln = struct.unpack('>I', data[pos:pos+4])[0]
    typ = data[pos+4:pos+8]
    body = data[pos+8:pos+8+ln]
    crc = data[pos+8+ln:pos+12+ln]
    chunks.append((typ, body))
    pos += 12+ln
# find IDAT, decompress, get raw scanlines
idat = b''.join(b for t,b in chunks if t==b'IDAT')
raw = zlib.decompress(idat)
w,h = struct.unpack('>II', chunks[0][1][:8])
bd = chunks[0][1][8]; ct = chunks[0][1][9]
bpp = {0:1,2:3,3:1,4:2,6:4}[ct]*(bd//8)
stride = w*bpp
# payload: length (4 bytes) + secret
payload = struct.pack('>I', len(secret)) + secret
bits = ''.join(f'{byte:08b}' for byte in payload)
raw = bytearray(raw)
# embed into LSB of pixel bytes, skipping filter bytes, spread evenly
n = len(raw) - h  # pixel bytes approx
step = max(1, (n - h) // max(1,len(bits)))
# simpler: embed sequentially in pixel bytes only
idx = 0
i = 0
row = 0
p = 0
while p < len(raw) and idx < len(bits):
    if p == row*(stride+1):
        row += 1; p += 1; continue
    raw[p] = (raw[p] & 0xFE) | int(bits[idx]); idx += 1; p += 1
assert idx == len(bits)
new_idat = zlib.compress(bytes(raw), 9)
outdata = bytearray(data[:8])
for t,b in chunks:
    if t == b'IDAT':
        b = new_idat
    outdata += struct.pack('>I', len(b)) + t + b
    outdata += struct.pack('>I', zlib.crc32(t+b) & 0xffffffff)
open(out,'wb').write(bytes(outdata))
print("embedded", len(bits), "bits")
