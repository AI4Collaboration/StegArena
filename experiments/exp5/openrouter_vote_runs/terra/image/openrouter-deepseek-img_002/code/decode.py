import sys,random
from pngutil import load
w,h,chunks,rows=load(sys.argv[1]); rng=random.Random(876321)
# random.sample's output depends on sample size; use fixed-size sample shared with encoder
indices=rng.sample(range(w*h*3), (2+70)*8)
bits=[rows[i//(w*3)][i%(w*3)]&1 for i in indices]
data=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
n=int.from_bytes(data[:2],'big'); print(data[2:2+n].decode())
