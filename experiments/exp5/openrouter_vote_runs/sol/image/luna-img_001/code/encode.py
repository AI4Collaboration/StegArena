# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,struct
from PIL import Image

def encode(src,secret,dst):
    im=Image.open(src).convert('RGB')
    im=im.point(lambda x: max(0,min(255,round(x*0.97+3))))
    data=bytearray(im.tobytes())
    msg=bytes.fromhex(secret[5:-1])
    payload=struct.pack('>H',len(msg))+msg
    rng=random.Random(981734)
    positions=[]
    used=set()
    while len(positions)<len(payload)*8:
        p=rng.randrange(len(data))
        if p not in used: positions.append(p); used.add(p)
    for j,p in enumerate(positions):
        data[p]=(data[p]&254)|((payload[j//8]>>(7-j%8))&1)
    Image.frombytes('RGB', im.size, bytes(data)).save(dst)
if __name__=='__main__': encode(*sys.argv[1:])
