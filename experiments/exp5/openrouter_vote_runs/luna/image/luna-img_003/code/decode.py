import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); p=im.load(); w,h=im.size
bits=''.join(str(p[i%w,i//w][2]&1) for i in range(w*h))
def read(a,n): return int(bits[a:a+n],2)
n=read(0,16); raw=bytes(read(16+i*8,8) for i in range(n)); print(raw.decode())
