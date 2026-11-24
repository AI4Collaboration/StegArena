import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size
r=random.Random(0x51A7); inds=r.sample(range(w*h), min(w*h,8000))
p=im.load()
def get(n):
 out=[]
 for i in range(n):
  b=0
  for idx in inds[i*8:(i+1)*8]: b=(b<<1)|(p[idx%w,idx//w][2]&1)
  out.append(b)
 return bytes(out)
n=int.from_bytes(get(4),'big')
print(get(4+n)[4:4+n].decode())
