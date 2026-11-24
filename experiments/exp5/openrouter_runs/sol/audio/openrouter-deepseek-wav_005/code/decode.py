import sys,wave
from encode import positions,mask
with wave.open(sys.argv[1],'rb') as w:
 data=w.readframes(w.getnframes())
p=positions(len(data)//2)
def read(n):
 out=bytearray()
 for _ in range(n):
  b=0
  for k in range(8):b=(b<<1)|(data[next(p)]&1)
  out.append(b)
 return bytes(out)
h=read(2);m=mask(2);n=int.from_bytes(bytes(a^b for a,b in zip(h,m)),'big')
s=read(n);m=mask(n+2)[2:]
print(bytes(a^b for a,b in zip(s,m)).decode())
