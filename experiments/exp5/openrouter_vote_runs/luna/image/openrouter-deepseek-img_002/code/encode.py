import sys,struct,zlib
src, secret, dst=sys.argv[1:]
p=open(src,'rb').read(); i=8; chunks=[]
while i<len(p):
 n=struct.unpack('>I',p[i:i+4])[0]; chunks.append((p[i+4:i+8],p[i+8:i+8+n])); i+=12+n
w,h,depth,ct=struct.unpack('>IIBB',chunks[0][1][:10])
assert depth==8 and ct==2
raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT'))
stride=w*3; rows=[]; pos=0; prev=bytearray(stride)
for y in range(h):
 f=raw[pos]; pos+=1; b=bytearray(raw[pos:pos+stride]); pos+=stride
 for x in range(stride):
  a=b[x-3] if x>=3 else 0; up=prev[x]; ul=prev[x-3] if x>=3 else 0
  if f==1:b[x]=(b[x]+a)&255
  elif f==2:b[x]=(b[x]+up)&255
  elif f==3:b[x]=(b[x]+((a+up)//2))&255
  elif f==4:
   q=a+up-ul; pa=abs(q-a);pb=abs(q-up);pc=abs(q-ul); pr=a if pa<=pb and pa<=pc else up if pb<=pc else ul;b[x]=(b[x]+pr)&255
 prev=b; rows.append(b)
data=secret.encode(); payload=struct.pack('>H',len(data))+data; bits=''.join(f'{v:08b}' for v in payload)
# Embed in blue-channel LSB, modifying pixel values at sparse positions
assert len(bits)<=w*h
for j,bit in enumerate(bits):
 b=rows[j//w]; k=(j%w)*3+2; b[k]=(b[k]&254)|int(bit)
out=bytearray(b'\x89PNG\r\n\x1a\n')
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
for t,d in chunks:
 if t==b'IDAT':continue
 if t==b'IEND':
  out+=chunk(b'IDAT',zlib.compress(b''.join(b'\0'+r for r in rows),9))
 out+=chunk(t,d)
open(dst,'wb').write(out)
