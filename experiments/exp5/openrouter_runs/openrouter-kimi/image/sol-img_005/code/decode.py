import sys,zlib,hashlib
b=open(sys.argv[1],'rb').read(); p=8; ids=[]
while p<len(b):
 n=int.from_bytes(b[p:p+4],'big'); typ=b[p+4:p+8]; dat=b[p+8:p+8+n]; p+=12+n
 if typ==b'IDAT': ids.append(dat)
raw=zlib.decompress(b''.join(ids)); W,H=1672,941; stride=W*3; rows=[]; q=0; prev=bytearray(stride)
def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); return a if pa<=pb and pa<=pc else b if pb<=pc else c
for y in range(H):
 f=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride
 for x in range(stride):
  a=cur[x-3] if x>=3 else 0; bb=prev[x]; c=prev[x-3] if x>=3 else 0
  if f==1: cur[x]=(cur[x]+a)&255
  elif f==2: cur[x]=(cur[x]+bb)&255
  elif f==3: cur[x]=(cur[x]+((a+bb)//2))&255
  elif f==4: cur[x]=(cur[x]+paeth(a,bb,c))&255
 rows.append(cur); prev=cur
bits=[]; N=W*H
for k in range(70*8):
 pos=(k*7919+12345)%N; y,x=divmod(pos,W); bits.append(rows[y][x*3+2]&1)
payload=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8)); stream=hashlib.shake_256(b'dune-2026').digest(len(payload)); print(bytes(x^y for x,y in zip(payload,stream)).decode())
