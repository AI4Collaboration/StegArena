import sys,random,hashlib
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB'); w,h=im.size; a=bytearray(im.tobytes())
payload=len(secret.encode()).to_bytes(2,'big')+secret.encode(); bits=[(v>>(7-i))&1 for v in payload for i in range(8)]
r=random.Random(482039); positions=r.sample(range(w*h*3),len(bits))
for p,b in zip(positions,bits):
 v=a[p]
 if v%2!=b:
  # choose +/-1 where possible, deterministically
  if v==0: a[p]=1
  elif v==255:a[p]=254
  else:a[p]=v+(1 if ((p*2654435761)&1) else -1)
Image.frombytes('RGB',(w,h),bytes(a)).save(out,'PNG',compress_level=9)
