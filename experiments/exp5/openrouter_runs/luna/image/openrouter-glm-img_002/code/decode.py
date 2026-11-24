import sys, random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size
r=random.Random(739182); ix=r.sample(range(w*h*3), 20000)
p=im.load()
def readbit(j):
 vals=[]
 for idx in ix[j*3:j*3+3]:
  vals.append(p[(idx//3)%w,(idx//3)//w][idx%3]&1)
 return int(sum(vals)>=2)
bits=[readbit(i) for i in range(16)]
n=int(''.join(map(str,bits)),2)
if n>10000: raise ValueError('bad payload')
bits=[readbit(i) for i in range(16+n*8)]
b=bytes(sum(bits[16+i*8+k]<<(7-k) for k in range(8)) for i in range(n))
print(b.decode())
