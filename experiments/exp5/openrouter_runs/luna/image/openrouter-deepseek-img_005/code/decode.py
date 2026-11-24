import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');p=im.load();w,h=im.size
bits=''.join(str(p[i%w,i//w][2]&1) for i in range(min(w*h,32)))
n=int(bits,2); bits=''.join(str(p[i%w,i//w][2]&1) for i in range(32+8*n))
out=bytes(int(bits[i:i+8],2) for i in range(32,len(bits),8));print(out.decode())
