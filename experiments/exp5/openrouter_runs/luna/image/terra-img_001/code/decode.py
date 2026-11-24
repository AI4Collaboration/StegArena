import sys,math
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w,h=im.size;p=im.load();n=w*h
step=104729
while math.gcd(step,n)!=1:step+=2
start=7919%n; out=bytearray(); val=0
for k in range(n):
 q=(start+k*step)%n; x=q%w;y=q//w
 val |= (p[x,y][2]&1) << (k%8)
 if k%8==7:
  if val==0: print(out.decode()); break
  out.append(val); val=0
