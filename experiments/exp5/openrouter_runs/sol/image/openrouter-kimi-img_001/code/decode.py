# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');a=im.tobytes()
# sample once for entire payload: random.sample has length-dependent behavior,
# use same fixed-size schedule in both programs.
positions=random.Random(38192051).sample(range(len(a)),576)
def read(ps):
 out=bytearray()
 for i in range(0,len(ps),8):
  n=0
  for p in ps[i:i+8]: n=(n<<1)|(a[p]&1)
  out.append(n)
 return bytes(out)
import hashlib
b=read(positions)
b=bytes(v ^ hashlib.sha256(b'cherry-water'+(i//32).to_bytes(4,'big')).digest()[i%32] for i,v in enumerate(b))
n=int.from_bytes(b[:2],'big');print(b[2:2+n].decode())
