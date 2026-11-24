import sys,struct,random
from PIL import Image
im=Image.open(sys.argv[1]); assert im.mode=='P'; p=im.tobytes(); loc=random.Random(20260418).sample(range(len(p)),8192); data=bytearray()
for i in range(0,len(loc),8):
 v=0
 for j in loc[i:i+8]: v=(v<<1)|(p[j]&1)
 data.append(v)
n=struct.unpack('>H',data[:2])[0]; print(bytes(data[2:2+n]).decode())
