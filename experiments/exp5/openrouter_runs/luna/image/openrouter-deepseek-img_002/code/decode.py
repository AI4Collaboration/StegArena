import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; pix=im.load(); rng=random.Random(0x51a7)

def read(n):
 positions=rng.sample(range(w*h*3),n)
 out=[]
 for pos in positions:
  p,c=divmod(pos,3); out.append(pix[p%w,p//w][c]&1)
 return bytes(sum(out[i+j]<<(7-j) for j in range(8)) for i in range(0,n,8))
head=read(16); length=int.from_bytes(head,'big'); rng=random.Random(0x51a7)
data=read((2+length)*8)[2:]
print(data.decode())
