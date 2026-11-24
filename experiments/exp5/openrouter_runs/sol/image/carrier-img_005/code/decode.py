# /// script
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
positions=random.Random(749213).sample(range(len(data)), 4096)
b=bytearray()
for i in range(0,len(positions),8):
    v=0
    for p in positions[i:i+8]:v=(v<<1)|(data[p]&1)
    b.append(v)
n=int.from_bytes(b[:2],'big')
print(bytes(b[2:2+n]).decode())
