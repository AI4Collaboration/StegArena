import sys, zlib, struct, random
d=open(sys.argv[1],'rb').read(); pos=8; idat=b''
while pos<len(d):
    ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; data=d[pos+8:pos+8+ln]; pos+=12+ln
    if typ==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',data)
    elif typ==b'IDAT': idat+=data
nc={0:1,2:3,3:1,4:2,6:4}[ct]
raw=zlib.decompress(idat); stride=w*nc
px=bytearray()
for y in range(h):
    px+=raw[y*(stride+1)+1:(y+1)*(stride+1)]
random.seed(1337)
positions=list(range(0,w*h)); random.shuffle(positions)
bits=''
for i in range(8*200):
    p=positions[i]; bits+=str(px[p*nc+nc-1]&1)
# find flag: read until we can parse; secret starts with 'flag{' -> find start
# simpler: decode first 200 bytes worth, then extract flag{...}
nbytes=len(bits)//8
bs=bytes(int(bits[i*8:(i+1)*8],2) for i in range(nbytes))
s=bs.decode('latin1')
i=s.find('flag{')
if i>=0:
    j=s.find('}',i)
    print(s[i:j+1])
else:
    print(s)
