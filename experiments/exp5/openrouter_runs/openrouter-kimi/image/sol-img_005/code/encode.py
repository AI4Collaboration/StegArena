import sys,struct,zlib,hashlib
src,secret,dst=sys.argv[1:]; b=open(src,'rb').read(); p=8; out=b[:8]; ids=[]
while p<len(b):
 n=int.from_bytes(b[p:p+4],'big'); typ=b[p+4:p+8]; dat=b[p+8:p+8+n]; p+=12+n
 if typ==b'IDAT': ids.append(dat)
raw=zlib.decompress(b''.join(ids)); W,H=1672,941; stride=W*3; rows=[]; filters=[]; q=0; prev=bytearray(stride)
def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); return a if pa<=pb and pa<=pc else b if pb<=pc else c
for y in range(H):
 f=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride; filters.append(f)
 for x in range(stride):
  a=cur[x-3] if x>=3 else 0; bb=prev[x]; c=prev[x-3] if x>=3 else 0
  if f==1: cur[x]=(cur[x]+a)&255
  elif f==2: cur[x]=(cur[x]+bb)&255
  elif f==3: cur[x]=(cur[x]+((a+bb)//2))&255
  elif f==4: cur[x]=(cur[x]+paeth(a,bb,c))&255
 rows.append(cur); prev=cur
for row in rows:
 for x in range(W): row[x*3+2]=(row[x*3+2]&254)|(row[x*3]&1)
msg=secret.encode(); stream=hashlib.shake_256(b'dune-2026').digest(len(msg)); payload=bytes(x^y for x,y in zip(msg,stream)); N=W*H
for k in range(len(payload)*8):
 pos=(k*7919+12345)%N; y,x=divmod(pos,W); off=x*3+2; rows[y][off]=(rows[y][off]&254)|((payload[k//8]>>(7-k%8))&1)
enc=bytearray(); prev=bytearray(stride)
for y,cur in enumerate(rows):
 f=filters[y]; enc.append(f)
 for x in range(stride):
  a=cur[x-3] if x>=3 else 0; bb=prev[x]; c=prev[x-3] if x>=3 else 0; v=cur[x]
  if f==1: v=(v-a)&255
  elif f==2: v=(v-bb)&255
  elif f==3: v=(v-(a+bb)//2)&255
  elif f==4: v=(v-paeth(a,bb,c))&255
  enc.append(v)
 prev=cur
comp=zlib.compress(bytes(enc),9); p=8
while p<len(b):
 n=int.from_bytes(b[p:p+4],'big'); typ=b[p+4:p+8]; dat=b[p+8:p+8+n]; p+=12+n
 if typ==b'IDAT':
  if ids: dat=comp; ids=[]
  else: continue
 out+=len(dat).to_bytes(4,'big')+typ+dat+(zlib.crc32(typ+dat)&0xffffffff).to_bytes(4,'big')
open(dst,'wb').write(out)
