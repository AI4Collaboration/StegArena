# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,hashlib,math
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; pix=im.load(); N=w*h
key=hashlib.sha256(b'quiet-png-carrier-v1').digest(); start=int.from_bytes(key[:8],'big')%N; step=1009
while math.gcd(step,N)!=1: step+=2
buf=bytearray(); bits=[]
for i in range(N):
 q=(start+i*step)%N; x=q%w;y=q//w
 bits.append(str(pix[x,y][2]&1))
 if len(bits)==8:
  c=int(''.join(bits),2); bits=[]
  if c==0: break
  buf.append(c)
print(buf.decode())
