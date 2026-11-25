import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w,h=im.size;p=im.load();ids=list(range(w*h));random.Random(0x51a7).shuffle(ids);pairs=[(ids[i],ids[i+1]) for i in range(0,len(ids)-1,2)]
def read(n):
 bits=[]
 for a,b in pairs[:n]:bits.append((p[a%w,a//w][2]+p[b%w,b//w][2])&1)
 return bytes(sum(bits[j+k]<<(7-k) for k in range(8)) for j in range(0,n,8))
h=read(40)
if h[:3]!=b'SG1':raise SystemExit('message not found')
l=int.from_bytes(h[3:5],'big');print(read((5+l)*8)[5:5+l].decode())
