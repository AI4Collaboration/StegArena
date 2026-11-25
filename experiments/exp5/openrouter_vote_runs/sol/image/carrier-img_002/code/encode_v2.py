# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def positions(n,k):
    rng=random.Random(824619731)
    used=set()
    while len(used)<k:
        p=rng.randrange(n)
        if p not in used:
            used.add(p)
            yield p

if __name__=='__main__':
    src,secret,out=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    data=bytearray(im.tobytes())
    rng=random.Random(932151)
    for j,v in enumerate(data):
        delta=rng.choice((-1,0,0,0,1))
        data[j]=max(0,min(255,v+delta))
    raw=secret.encode()
    payload=len(raw).to_bytes(2,'big')+raw
    mask=hashlib.shake_256(b'fjord-light-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    for p,i in zip(positions(len(data),len(payload)*8),range(len(payload)*8)):
        data[p]=(data[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(out)
