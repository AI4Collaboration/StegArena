import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA');p=im.load();w,h=im.size
def b(o):
 v=0
 for i in range(8):v=v*2+(p[(o+i)%w,(o+i)//w][3]&1)
 return v
n=b(0)*256+b(8);print(bytes(b(16+i*8) for i in range(n)).decode())
