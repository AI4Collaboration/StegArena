import sys,struct,zlib,hashlib
b=open(sys.argv[1],'rb').read(); i=8; ids=[]
while i<len(b):
 n=struct.unpack('>I',b[i:i+4])[0]; t=b[i+4:i+8]; d=b[i+8:i+8+n]; i+=n+12
 if t==b'IHDR': w,h,depth,typ,_,_,_=struct.unpack('>IIBBBBB',d)
 if t==b'IDAT': ids.append(d)
raw=zlib.decompress(b''.join(ids)); stride=w*3; pix=bytearray(); prev=bytearray(stride); off=0
for y in range(h):
 f=raw[off]; off+=1; cur=bytearray(raw[off:off+stride]); off+=stride
 for x in range(stride):
  a=cur[x-3] if x>=3 else 0; bb=prev[x]; c=prev[x-3] if x>=3 else 0
  if f==1: cur[x]=(cur[x]+a)&255
  elif f==2: cur[x]=(cur[x]+bb)&255
  elif f==3: cur[x]=(cur[x]+((a+bb)//2))&255
  elif f==4:
   p=a+bb-c; pa=abs(p-a); pb=abs(p-bb); pc=abs(p-c); pr=a if pa<=pb and pa<=pc else (bb if pb<=pc else c)
   cur[x]=(cur[x]+pr)&255
 pix+=cur; prev=cur
state=int.from_bytes(hashlib.sha256(b'fjord-image-v1-positions').digest(),'big'); N=len(pix); used=set(); bits=[]
while len(bits)<16:
 state=(6364136223846793005*state+1442695040888963407)&((1<<64)-1); p=(state>>16)%N
 if p not in used: used.add(p); bits.append((pix[p]>>2)&1)
length=int(''.join(map(str,bits)),2); data=bytearray()
for j in range(length):
 v=0
 for k in range(8):
  while True:
   state=(6364136223846793005*state+1442695040888963407)&((1<<64)-1); p=(state>>16)%N
   if p not in used: used.add(p); break
  v=(v<<1)|((pix[p]>>2)&1)
 data.append(v)
out=b''; n=0
while len(out)<len(data): out+=hashlib.sha256(b'fjord-image-v1'+struct.pack('>I',n)).digest(); n+=1
print(bytes(a^b for a,b in zip(data,out)).decode())
