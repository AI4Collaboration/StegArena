# /// script
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); data=im.tobytes()
positions=random.Random(582091734).sample(range(len(data)),65536)
def read(start,n):
 result=bytearray()
 for i in range(start,start+n*8,8):
  v=0
  for j in range(8): v=(v<<1)|(data[positions[i+j]]&1)
  result.append(v)
 return bytes(result)
n=int.from_bytes(read(0,2),'big')
print(read(16,n).decode())
