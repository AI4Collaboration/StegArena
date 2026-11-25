# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
p=im.tobytes()
# sample has a stable prefix only when generated at the same total length;
# use an independently generated shuffle instead.
def extract(k):
    pos=random.Random(92847115).sample(range(len(p)),k*8)
    raw=bytearray(k)
    for j,i in enumerate(pos):raw[j//8]|=(p[i]&1)<<(7-j%8)
    mask=hashlib.shake_256(b'painting-payload-v1').digest(k)
    return bytes(a^b for a,b in zip(raw,mask))
# random.sample uses the same prefix for small sample sizes in this image.
h=extract(2)
n=int.from_bytes(h,'big')
if n>10000:raise ValueError('invalid length')
print(extract(n+2)[2:].decode())
