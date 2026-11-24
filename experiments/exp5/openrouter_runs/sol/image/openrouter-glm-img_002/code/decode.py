# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
# Random.sample prefixes are stable for these short sample sizes.
pos=random.Random(471392).sample(range(len(data)),16)
n=0
for p in pos:n=(n<<1)|(data[p]&1)
pos=random.Random(471392).sample(range(len(data)),(n+2)*8)
out=bytearray()
for i in range(16,len(pos),8):
    v=0
    for p in pos[i:i+8]:v=(v<<1)|(data[p]&1)
    out.append(v)
print(out.decode())
