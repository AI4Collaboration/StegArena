# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
a=im.tobytes()
positions=random.Random(91842761).sample(range(len(a)),16)
n=0
for p in positions: n=(n<<1)|(a[p]&1)
positions=random.Random(91842761).sample(range(len(a)),(n+2)*8)
data=bytearray()
for i in range(16,len(positions),8):
    v=0
    for p in positions[i:i+8]: v=(v<<1)|(a[p]&1)
    data.append(v)
print(data.decode())
