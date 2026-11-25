import sys
from PIL import Image
import numpy as np

a=np.array(Image.open(sys.argv[1]).convert('RGB'))
flat=a.reshape(-1)
rng=np.random.default_rng(918273645)
idx=rng.permutation(flat.size)[:600]
bits=flat[idx]&1
def read(start,n):
    v=0
    for bit in bits[start:start+n]: v=(v<<1)|int(bit)
    return v
length=read(0,16)
print(bytes(read(16+i*8,8) for i in range(length)).decode())
