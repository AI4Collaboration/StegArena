# /// script
# dependencies = ["pillow"]
# ///
import sys, random, hashlib
from PIL import Image

def main():
    src, secret, dst = sys.argv[1:]
    im=Image.open(src).convert('RGB')
    buf=bytearray(im.tobytes())
    noise=random.Random(391285)
    for j in range(min(12000,len(buf))):
        buf[j]=(buf[j]&254)|noise.getrandbits(1)
    payload=secret.encode()
    payload=len(payload).to_bytes(2,'big')+payload
    mask=hashlib.shake_256(b'dune-palette-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    positions=random.Random(738291).sample(range(len(buf)),len(payload)*8)
    for i,p in enumerate(positions):
        buf[p]=(buf[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB', im.size, bytes(buf)).save(dst)
if __name__=='__main__': main()
