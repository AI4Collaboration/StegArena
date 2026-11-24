# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

a=Image.open(sys.argv[1]).convert('RGB').tobytes()
# Sampling a fixed full list ensures prefix consistency for any payload size.
def read(n):
    positions=random.Random(71289351).sample(range(len(a)),n*8)
    out=bytearray(n)
    for i,p in enumerate(positions):out[i//8]|=(a[p]&1)<<(7-i%8)
    mask=hashlib.shake_256(b'alpine-light-v1').digest(n)
    return bytes(x^y for x,y in zip(out,mask))
n=int.from_bytes(read(2),'big')
print(read(n+2)[2:].decode())
