import sys, zlib, struct
sys.stderr.write('start\n')

inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
data = open(inp,'rb').read()
# parse IDAT, decode pixels
pos = 8; idat = b''; ihdr=None; chunks=[]
sys.stderr.write('begin\n')
while pos < len(data):
    ln = struct.unpack('>I', data[pos:pos+4])[0]
    typ = data[pos+4:pos+8]
    payload = data[pos+8:pos+8+ln]
    chunks.append((typ,payload))
    if typ==b'IHDR': ihdr=payload
    if typ==b'IDAT': idat += payload
    pos += 12+ln
sys.stderr.write('parsed %d chunks idat %d\n' % (len(chunks), len(idat)))
w,h,bd,ct = struct.unpack('>IIBB', ihdr[:10])
assert bd==8 and ct==2
sys.stderr.write('decompressing\n')
raw = zlib.decompress(idat)
sys.stderr.write('raw %d\n'%len(raw))
bpp=3; stride=w*bpp
# filter decode
out_rows=[]; prev=bytearray(stride)
p=0
for y in range(h):
    f=raw[p]; p+=1
    row=bytearray(raw[p:p+stride]); p+=stride
    if f==0: pass
    elif f==1:
        for i in range(stride): row[i]=(row[i]+row[i-bpp])&255
    elif f==2:
        for i in range(stride): row[i]=(row[i]+prev[i])&255
    elif f==3:
        for i in range(stride): row[i]=(row[i]+((row[i-bpp] if i>=bpp else 0)+prev[i])//2)&255
    elif f==4:
        for i in range(stride):
            a=row[i-bpp] if i>=bpp else 0; b=prev[i]; c=prev[i-bpp] if i>=bpp else 0
            pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c)
            pr = a if (pa<=pb and pa<=pc) else (b if pb<=pc else c)
            row[i]=(row[i]+pr)&255
    out_rows.append(bytes(row)); prev=row
sys.stderr.write('decoded\n')
pixels=bytearray(b''.join(out_rows))
import random
random.seed(1234)
noise = bytes(random.randint(0,6) for _ in range(1<<16))
for off in range(0, len(pixels), 1<<16):
    chunk = noise[:len(pixels)-off]
    pixels[off:off+len(chunk)] = bytes((a+b-3)&255 for a,b in zip(pixels[off:off+len(chunk)], chunk))
# embed: header magic + len + data in LSBs of blue channel, spread by stride
msg = secret
bits = []
for byte in msg:
    for k in range(8): bits.append((byte>>k)&1)
hdr = len(msg).to_bytes(4,'big')
hb=[]
for byte in hdr:
    for k in range(8): hb.append((byte>>k)&1)
allbits = hb+bits
step = 7  # use every 7th blue channel LSB
n = len(allbits)*step
assert n < len(pixels)//3
idx=0
for b in allbits:
    pixels[3*idx+2] = (pixels[3*idx+2] & 0xFE) | b
    idx += step
# re-encode with filter 0
sys.stderr.write('embedded\n')
raw2 = bytearray()
for y in range(h):
    raw2.append(0)
    raw2 += pixels[y*stride:(y+1)*stride]
sys.stderr.write('rebuilt\n')
idat2 = zlib.compress(bytes(raw2), 9)
# rebuild: keep all chunks except IDAT, replace IDATs with one
res = bytearray(b'\x89PNG\r\n\x1a\n')
for typ,payload in chunks:
    if typ==b'IDAT': continue
    if typ==b'IEND':
        c = struct.pack('>I', len(idat2)) + b'IDAT' + idat2
        c += struct.pack('>I', zlib.crc32(b'IDAT'+idat2)&0xffffffff)
        res += c
    res += struct.pack('>I', len(payload)) + typ + payload
    res += struct.pack('>I', zlib.crc32(typ+payload)&0xffffffff)
open(out,'wb').write(bytes(res))
