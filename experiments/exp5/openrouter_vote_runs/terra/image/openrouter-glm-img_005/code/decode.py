import sys,random,hashlib
from pngutil import read
_,rows,_,_=read(sys.argv[1]); stride=len(rows[0]);rng=random.Random(729024);bits=[];data=bytearray();n=None;mask=hashlib.shake_256(b'pixel carrier v1').digest(1024)
for p in rng.sample(range(len(rows)*(stride//6)),len(rows)*(stride//6)):
 y,x=divmod(p,stride//6);x*=6
 if abs(rows[y][x]-rows[y][x+3])!=1:continue
 bits.append(rows[y][x]&1)
 if len(bits)==8:
  v=0
  for b in bits:v=v*2+b
  data.append(v^mask[len(data)]);bits=[]
  if len(data)==2:n=int.from_bytes(data,'big');assert n<=1022
  if n is not None and len(data)==n+2:break
print(data[2:].decode())
