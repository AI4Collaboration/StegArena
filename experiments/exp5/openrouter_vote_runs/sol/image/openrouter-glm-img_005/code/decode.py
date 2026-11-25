# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); a=im.tobytes()
def read(n):
 p=random.Random(48319027).sample(range(len(a)),n*8)
 data=bytes(sum((a[p[j*8+k]]&1)<<(7-k) for k in range(8)) for j in range(n))
 return bytes(x^y for x,y in zip(data,hashlib.shake_256(b'palette-dither-v1').digest(n)))
n=int.from_bytes(read(2),'big')
print(read(n+2)[2:].decode())
