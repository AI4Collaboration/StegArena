import sys, random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size
r=random.Random(0x5A17C0DE)
pix=im.load()
def get(n):
 ids=r.sample(range(w*h),n)
 bits=[]
 for idx in ids:
  bits.append(pix[idx%w,idx//w][2]&1)
 out=bytearray()
 for i in range(0,n,8):
  v=0
  for b in bits[i:i+8]: v=(v<<1)|b
  out.append(v)
 return out
length=int.from_bytes(get(32),'big')
print(bytes(get(8*length)).decode(),end='')
