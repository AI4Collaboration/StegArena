import sys
from PIL import Image
import numpy as np
im=np.array(Image.open(sys.argv[1]).convert('RGB')); n=im.shape[0]*im.shape[1]
rng=np.random.default_rng(0x51A7); idx=rng.permutation(n)
bits=im.reshape(-1,3)[idx,0]&1
raw=np.packbits(bits).tobytes(); length=int.from_bytes(raw[:2],'big')
print(raw[2:2+length].decode(),end='')
