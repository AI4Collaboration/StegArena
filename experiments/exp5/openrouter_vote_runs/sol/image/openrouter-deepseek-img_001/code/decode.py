import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
pos=random.Random(883712904).sample(range(len(data)),8192)
def get(start,count):
    out=bytearray()
    for i in range(start,start+count*8,8):
        v=0
        for p in pos[i:i+8]: v=(v<<1)|(data[p]&1)
        out.append(v)
    return bytes(out)
n=int.from_bytes(get(0,2),'big')
print(get(16,n).decode(),end='')
