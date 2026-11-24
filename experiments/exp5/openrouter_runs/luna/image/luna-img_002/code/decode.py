import sys
from PIL import Image
p=list(Image.open(sys.argv[1]).convert('RGBA').getdata())
def byte(k):
 v=0
 for i in range(8): v=(v<<1)|(p[k*8+i][3]&1)
 return v
n=byte(0)*256+byte(1)
print(bytes(byte(i) for i in range(2,2+n)).decode(),end='')
