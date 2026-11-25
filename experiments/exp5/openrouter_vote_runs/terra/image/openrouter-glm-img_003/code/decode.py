import sys,random,struct
from pngutil import load
_,_,pixels,_,_,_=load(sys.argv[1]); r=random.Random(664138)
# sample's first elements are consistent for these small sample sizes
indexes=r.sample(range(len(pixels)//2,len(pixels)),32); n=0
for i in indexes: n=(n<<1)|(pixels[i]&1)
assert n<100000
r=random.Random(664138); indexes=r.sample(range(len(pixels)//2,len(pixels)),(4+n)*8); data=bytearray()
for j in range(32,len(indexes),8):
 v=0
 for i in indexes[j:j+8]: v=(v<<1)|(pixels[i]&1)
 data.append(v)
print(data.decode())
