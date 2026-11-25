# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
pos=random.Random(917350214).sample(range(len(data)),8192)
raw=bytearray()
for i in range(0,8192,8):
    v=0
    for p in pos[i:i+8]: v=(v<<1)|(data[p]&1)
    raw.append(v)
mask=hashlib.shake_256(b'petal-stream-v1').digest(len(raw))
raw=bytes(a^b for a,b in zip(raw,mask))
n=int.from_bytes(raw[:2],'big')
s=raw[2:2+n]
print('flag{'+s[1:].hex()+'}' if s[:1]==b'\xff' else s.decode())
