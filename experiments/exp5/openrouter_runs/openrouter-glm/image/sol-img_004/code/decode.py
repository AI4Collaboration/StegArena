import sys, zlib, struct
d=open(sys.argv[1],'rb').read()
pos=8; idat=b''
while pos<len(d):
    ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]
    if typ==b'IDAT': idat+=d[pos+8:pos+8+ln]
    pos+=12+ln
raw=zlib.decompress(idat)
# parse header for stride
pos=8
while pos<len(d):
    ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]
    if typ==b'IHDR':
        w=struct.unpack('>I',d[pos+8:pos+12])[0]
        break
    pos+=12+ln
stride=w*3
types=[]
p=0
while p<len(raw):
    types.append(raw[p]); p+=1+stride
bits=[1 if t==1 else 0 for t in types]
# find marker
start=None
for i in range(len(bits)-16):
    if bits[i:i+8]==[1]*8 and bits[i+8:i+16]!=[1]*8:
        start=i+8; break
if start is None:
    print("NOT FOUND"); sys.exit(1)
out=bytearray(); i=start
while i+8<=len(bits):
    if bits[i:i+8]==[0]*8: break
    v=0
    for j in range(8): v|=bits[i+j]<<j
    out.append(v); i+=8
print(out.decode())
