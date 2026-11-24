import sys, os
try:
    from PIL import Image
except ImportError:
    os.execvp('uv',['uv','run','--python','3.12','--with','pillow','python',__file__,*sys.argv[1:]])
import random
im=Image.open(sys.argv[1]).convert('RGB'); pixels=im.tobytes()
# sample is prefix-stable for this large population and small sample sizes
rng=random.Random(914731); positions=[]; seen=set()
def getbyte():
    n=0
    for _ in range(8):
        p=rng.randrange(len(pixels))
        while p in seen: p=rng.randrange(len(pixels))
        seen.add(p); n=(n<<1)|(pixels[p]&1)
    return n
length=int.from_bytes(bytes(getbyte() for _ in range(4)),'big')
if length>100000: raise ValueError('Invalid message')
print(bytes(getbyte() for _ in range(length)).decode())
