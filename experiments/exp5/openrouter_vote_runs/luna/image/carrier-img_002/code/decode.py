import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); a=im.tobytes(); w,h=im.size
r=random.Random(482039); ps=r.sample(range(w*h*3),4096); bits=[a[p]&1 for p in ps]
data=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8));n=int.from_bytes(data[:2],'big');print(data[2:2+n].decode(),end='')
