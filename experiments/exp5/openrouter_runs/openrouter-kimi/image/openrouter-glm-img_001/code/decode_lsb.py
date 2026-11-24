import sys,struct,zlib,hashlib,random

def stream(key,n):
 out=b''; i=0
 while len(out)<n:
  out+=hashlib.sha256(key+struct.pack('>I',i)).digest(); i+=1
 return out[:n]
d=open(sys.argv[1],'rb').read(); p=8; ids=[]; ih=None
while p<len(d):
 n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; p+=12+n
 if t==b'IHDR': ih=v
 if t==b'IDAT': ids.append(v)
w,h,bd,ct,_,_,inter=struct.unpack('>IIBBBBB',ih); bpp=3 if ct==2 else 4; stride=w*bpp
raw=zlib.decompress(b''.join(ids)); rows=[]; prev=bytearray(stride); p=0
for y in range(h):
 ft=raw[p]; p+=1; cur=bytearray(raw[p:p+stride]); p+=stride
 for x in range(stride):
  a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
  if ft==1: cur[x]=(cur[x]+a)&255
  elif ft==2: cur[x]=(cur[x]+b)&255
  elif ft==3: cur[x]=(cur[x]+((a+b)//2))&255
  elif ft==4:
   q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
   cur[x]=(cur[x]+pr)&255
 rows.append(cur); prev=cur
rng=random.Random(731942); pos=list(range(w*h*bpp)); rng.shuffle(pos)
bits=[rows[i//stride][i%stride]&1 for i in pos[:2048]]
payload=bytes(sum(bits[j+i]<<(7-i) for i in range(8)) for j in range(0,len(bits),8))
payload=bytes(a^b for a,b in zip(payload,stream(b'sakura-cover-v1',len(payload))))
assert payload[:3]==b'SG1'
print(payload[4:4+payload[3]].decode())
