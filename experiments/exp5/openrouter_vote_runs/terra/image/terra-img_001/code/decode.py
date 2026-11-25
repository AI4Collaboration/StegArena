import sys,random
from pngutil import read
_,rows,filters=read(sys.argv[1]); rng=lambda n:random.Random(72939184).sample(range(len(rows)),n)
bits=[filters[p]&1 for p in rng(16)]; length=sum(b<<(15-i) for i,b in enumerate(bits)); assert (length+2)*8<=len(rows)
bits=[filters[p]&1 for p in rng((length+2)*8)];print(bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(16,len(bits),8)).decode())
