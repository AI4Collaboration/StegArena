# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
pos=random.Random(63950177).sample(range(len(data)),8192)
def extract(start,n):
    return bytes(sum(((data[pos[start+i*8+j]]>>1)&1)<<(7-j) for j in range(8)) for i in range(n))
n=int.from_bytes(extract(0,2),'big')
print(extract(16,n).decode())
