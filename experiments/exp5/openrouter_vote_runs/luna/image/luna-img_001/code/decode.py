import sys,struct,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); p=im.load();w,h=im.size
r=random.Random(726381);inds=list(range(w*h));r.shuffle(inds)
def take(n): return ''.join(str(p[i%w,i//w][2]&1) for i in inds[:n])
a=int(take(32),2); n=32+a*8
bits=''.join(str(p[i%w,i//w][2]&1) for i in inds[32:32+a*8])
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
