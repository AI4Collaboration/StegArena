import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); bits=[]
for p in im.getdata(): bits.extend(str(c&1) for c in p)
out=bytearray()
for i in range(0,len(bits)-7,8):
 b=int(''.join(bits[i:i+8]),2)
 if b==0: break
 out.append(b)
print(out.decode())
