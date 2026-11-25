import sys
from PIL import Image
import numpy as np
import hashlib
src, msg, dst=sys.argv[1:]
im=Image.open(src).convert('RGB'); a=np.array(im)
data=msg.encode(); payload=len(data).to_bytes(2,'big')+data
bits=np.unpackbits(np.frombuffer(payload,dtype=np.uint8))
# Seeded permutation makes payload positions nonsequential; key derived from image dimensions.
n=a.shape[0]*a.shape[1]
rng=np.random.default_rng(0x51A7)
idx=rng.permutation(n)[:len(bits)]
flat=a.reshape(-1,3)
# Use blue channel LSB
flat[idx,0]=(flat[idx,0]&254)|bits
Image.fromarray(a).save(dst,format='PNG',compress_level=9)
