# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, hashlib
from PIL import Image
src, secret, out = sys.argv[1:]
im=Image.open(src).convert('RGB')
raw=secret.encode()+b'\0'
bits=''.join(f'{x:08b}' for x in raw)
pix=im.load(); w,h=im.size
# Scatter bits deterministically across the image; modify only a single blue LSB.
N=w*h
key=hashlib.sha256(b'quiet-png-carrier-v1').digest()
start=int.from_bytes(key[:8],'big')%N
step=1009
while __import__('math').gcd(step,N)!=1: step+=2
for i,bit in enumerate(bits):
 q=(start+i*step)%N; x=q%w;y=q//w
 r,g,b=pix[x,y]; pix[x,y]=(r,g,(b&254)|int(bit))
im.save(out,format='PNG',compress_level=9)
