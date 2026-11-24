import sys, zlib, struct
data = open(sys.argv[1],'rb').read()
pos=8; idat=b''; ihdr=None
while pos < len(data):
    ln = struct.unpack('>I', data[pos:pos+4])[0]
    typ = data[pos+4:pos+8]; payload=data[pos+8:pos+8+ln]
    if typ==b'IHDR': ihdr=payload
    if typ==b'IDAT': idat+=payload
    pos += 12+ln
w,h,bd,ct = struct.unpack('>IIBB', ihdr[:10])
raw = zlib.decompress(idat)
bpp=3; stride=w*bpp
rows=[]; prev=bytearray(stride); p=0
for y in range(h):
    f=raw[p]; p+=1
    row=bytearray(raw[p:p+stride]); p+=stride
    if f==1:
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
    rows.append(bytes(row)); prev=row
pixels=b''.join(rows)
step=7
def readbits(count):
    out=[]
    for i in range(count):
        out.append(pixels[3*i*step+2]&1)
    return out
hb = readbits(32)
ln=0
for i,b in enumerate(hb): ln |= b<<i%8 if False else 0
# reconstruct little-endian per byte
lnb=bytearray(4)
for i,b in enumerate(hb): lnb[i//8] |= b<<(i%8)
ln = int.from_bytes(bytes(lnb),'big')
bits = readbits(32+ln*8)[32:]
msg=bytearray(ln)
for i,b in enumerate(bits): msg[i//8] |= b<<(i%8)
print(msg.decode())
