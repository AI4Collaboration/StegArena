import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');p=im.load();w,h=im.size
def get(n): return ''.join(str(p[i%w,i//w][0]&1) for i in range(n))
n=int(get(16),2); bits=get((n+2)*8)
print(bytes(int(bits[i:i+8],2) for i in range(16,len(bits),8)).decode(),end='')
