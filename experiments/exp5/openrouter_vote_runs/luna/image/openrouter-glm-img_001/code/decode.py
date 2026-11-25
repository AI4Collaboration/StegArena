import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); p=im.load(); w,h=im.size
bits=[]
for y in range(h):
 for x in range(w):
  bits.append(str(p[x,y][len(bits)%3]&1))
  if len(bits)%8==0:
   b=bytes(int(''.join(bits[i:i+8]),2) for i in range(0,len(bits),8))
   try:
    s=b.decode('ascii')
    if s.startswith('flag{') and s.endswith('}'): print(s);raise SystemExit
   except UnicodeDecodeError: pass
