import sys,wave,random
from pathlib import Path
p=sys.argv[1]
raw=Path(p).read_bytes()
with wave.open(p,'rb') as w:
 n=w.getnframes()*w.getnchannels(); width=w.getsampwidth()
if width != 2: raise ValueError('expected 16-bit PCM')
s=[int.from_bytes(raw[44+2*i:46+2*i],'little',signed=True) for i in range(n)]
c=[i for i,x in enumerate(s) if abs(x)<1800]
random.Random(638102).shuffle(c)
bits=[s[i]&1 for i in c[:560]]
out=bytes(sum(bits[k+j]<<j for j in range(8)) for k in range(0,560,8))
print(out.decode())
