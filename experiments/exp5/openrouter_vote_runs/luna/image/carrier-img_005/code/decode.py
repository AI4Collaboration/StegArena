import sys,hashlib,math,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w,h=im.size;n=w*h
seed=hashlib.sha256(b'picture-carrier-v1').digest();a=int.from_bytes(seed[:8],'big')%n
while a==0 or math.gcd(a,n)!=1:a=(a+1)%n
b=int.from_bytes(seed[8:16],'big')%n
pix=im.load()
order=list(range(n)); random.Random(0x71823).shuffle(order)
def getbyte(start):
 v=0
 for j in range(8):
  i=start+j;p=order[i];v=(v<<1)|(pix[p%w,p//w][2]&1)
 return v
length=(getbyte(0)<<8)|getbyte(8)
out=bytes(getbyte(16+8*i) for i in range(length))
print(out.decode())
