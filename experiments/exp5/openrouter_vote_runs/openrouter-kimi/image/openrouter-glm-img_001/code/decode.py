# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
import sys, random
import numpy as np
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
a = np.asarray(im,dtype=np.float64)
y = 0.299*a[:,:,0] + 0.587*a[:,:,1] + 0.114*a[:,:,2]
h,w=y.shape; bh,bw=h//8,w//8
C=np.array([[np.cos((2*x+1)*k*np.pi/16)*(np.sqrt(1/8) if k==0 else 0.5) for x in range(8)] for k in range(8)])
rng=random.Random(0x51A7E)
blocks=rng.sample(range(bh*bw),16+1024*8)
def getbit(n):
 by,bx=divmod(n,bw); d=C@y[by*8:by*8+8,bx*8:bx*8+8]@C.T
 return int(round(d[3,4]/40.0))&1
n=sum(getbit(p)<<(15-i) for i,p in enumerate(blocks[:16]))
data=bytes(sum(getbit(p)<<(7-i) for i,p in enumerate(blocks[16+j:24+j])) for j in range(0,n*8,8))
print(data.decode())
