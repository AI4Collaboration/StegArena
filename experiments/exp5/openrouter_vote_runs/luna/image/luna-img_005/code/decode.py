import sys, random, hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size
indexes=list(range(w*h)); random.Random(int.from_bytes(hashlib.sha256(b'landscape').digest()[:8],'big')).shuffle(indexes); p=im.load()
def read(n): return ''.join(str(p[indexes[i]%w,indexes[i]//w][2]&1) for i in range(n))
n=int(read(16),2); bits=read(16+n*8)[16:]
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
