# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def main():
    buf=Image.open(sys.argv[1]).convert('RGB').tobytes()
    # Sampling a fixed upper bound gives the same prefix for this image size.
    rng=random.Random(738291)
    # random.sample uses the same selection algorithm for these payload sizes.
    pos=rng.sample(range(len(buf)),16)
    head=bytearray(2)
    for i,p in enumerate(pos): head[i//8]|=(buf[p]&1)<<(7-i%8)
    mask=hashlib.shake_256(b'dune-palette-v1').digest(2)
    n=int.from_bytes(bytes(a^b for a,b in zip(head,mask)),'big')
    pos=random.Random(738291).sample(range(len(buf)),(n+2)*8)
    data=bytearray(n+2)
    for i,p in enumerate(pos): data[i//8]|=(buf[p]&1)<<(7-i%8)
    mask=hashlib.shake_256(b'dune-palette-v1').digest(n+2)
    print(bytes(a^b for a,b in zip(data,mask))[2:].decode())
if __name__=='__main__': main()
