import sys, random
from encode import data_region
buf=open(sys.argv[1],'rb').read(); start,size=data_region(buf)
rng=random.Random(918237164)
# sample() output depends on sample size, so use the fixed length encoded below.
# The first two bytes are replicated in the fixed 16-bit sample.
pos=rng.sample(range(size//2*9//10),16)
n=0
for p in pos: n=(n<<1)|(buf[start+p*2]&1)
pos=random.Random(918237164).sample(range(size//2*9//10),(n+2)*8)
out=bytearray()
for k in range(n):
    b=0
    for p in pos[16+k*8:24+k*8]: b=(b<<1)|(buf[start+p*2]&1)
    out.append(b)
print(out.decode('utf-8'))
