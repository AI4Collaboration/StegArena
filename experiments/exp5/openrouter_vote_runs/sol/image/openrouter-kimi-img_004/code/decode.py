import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
ps=random.Random(197346).sample(range(im.width*im.height),8192)
def read(start,count):
 out=bytearray()
 for i in range(start,start+count*8,8):
  v=0
  for p in ps[i:i+8]:v=v*2+(data[p*3+2]&1)
  out.append(v)
 return bytes(out)
n=int.from_bytes(read(0,2),'big')
payload=read(16,n)
print('flag{'+payload.hex()+'}' if n==32 else payload.decode())
