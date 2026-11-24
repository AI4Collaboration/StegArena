import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
bits=[]
for p in im.getdata(): bits.extend(str(c&1) for c in p)
def get(a,n): return int(''.join(bits[a:a+n]),2)
n=get(0,16); raw=bytes(get(16+i*8,8) for i in range(n)); print(raw.decode(),end='')
