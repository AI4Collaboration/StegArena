# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def positions(n,k):
    return random.Random(19281371).sample(range(n),k)

def main():
    im=Image.open(sys.argv[1]).convert('RGB')
    a=bytearray(im.tobytes())
    s=sys.argv[2].encode()
    raw=len(s).to_bytes(2,'big')+s
    mask=hashlib.shake_256(b'mountain-water-v1').digest(len(raw))
    raw=bytes(x^y for x,y in zip(raw,mask))
    for p,b in zip(positions(len(a), len(raw)*8), ((v>>i)&1 for v in raw for i in range(7,-1,-1))):
        if a[p]&1 != b:
            a[p] = a[p]+1 if a[p]==0 else a[p]-1 if a[p]==255 else a[p]+random.choice((-1,1))
    Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
if __name__=='__main__':main()
