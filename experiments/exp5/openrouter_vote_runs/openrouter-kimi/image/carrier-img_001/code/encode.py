import sys,struct,zlib,binascii,hashlib
src,secret,dst=sys.argv[1:4]; data=secret.encode(); payload=struct.pack('>I',len(data))+data
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
png=open(src,'rb').read();pos=8;chunks=[];comp=b''
while pos<len(png):
 n=struct.unpack('>I',png[pos:pos+4])[0];t=png[pos+4:pos+8];d=png[pos+8:pos+8+n]
 if t==b'IDAT':comp+=d
 else:chunks.append((t,d))
 pos+=n+12
orig=zlib.decompress(comp);w,h=1672,941;stride=w*3+1
eligible=[y for y in range(h) if orig[y*stride] in (3,4)]
eligible.sort(key=lambda y:hashlib.sha256(b'filter-v2'+str(y).encode()).digest())
selected=set(eligible[:len(bits)]); bitrow={y:bits[i] for i,y in enumerate(eligible[:len(bits)])}
raw=bytearray(orig);prev=bytes(w*3)
for y in range(h):
 row=orig[y*stride:(y+1)*stride];ft=row[0];rec=bytearray(w*3)
 for j,v in enumerate(row[1:]):
  a=rec[j-3] if j>=3 else 0;b=prev[j];c=prev[j-3] if j>=3 else 0
  if ft==0:q=v
  elif ft==1:q=v+a
  elif ft==2:q=v+b
  elif ft==3:q=v+(a+b)//2
  else:
   p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);q=v+(a if pa<=pb and pa<=pc else b if pb<=pc else c)
  rec[j]=q&255
 if y in selected:
  nf=3+bitrow[y];raw[y*stride]=nf
  for j in range(w*3):
   a=rec[j-3] if j>=3 else 0;b=prev[j];c=prev[j-3] if j>=3 else 0
   if nf==3:pred=(a+b)//2
   else:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
   raw[y*stride+1+j]=(rec[j]-pred)&255
 prev=rec
new=zlib.compress(bytes(raw),9);out=bytearray(png[:8])
for t,d in chunks:
 if t==b'IEND':
  out+=struct.pack('>I',len(new))+b'IDAT'+new+struct.pack('>I',binascii.crc32(b'IDAT'+new)&0xffffffff);d=b''
 out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)
open(dst,'wb').write(out)
