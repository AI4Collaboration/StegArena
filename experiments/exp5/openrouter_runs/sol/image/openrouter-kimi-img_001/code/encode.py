# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,struct
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
im=im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS)
a=bytearray(im.tobytes()); s=sys.argv[2].encode(); data=struct.pack('>H',len(s))+s
import hashlib
data=bytes(v ^ hashlib.sha256(b'cherry-water'+(i//32).to_bytes(4,'big')).digest()[i%32] for i,v in enumerate(data))
positions=random.Random(38192051).sample(range(len(a)),576)
for i,p in enumerate(positions[:len(data)*8]):
 a[p]=(a[p]&254)|((data[i//8]>>(7-i%8))&1)
Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
