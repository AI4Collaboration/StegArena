# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def main():
    src,secret,dest=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    a=bytearray(im.tobytes())
    s=secret.encode(); data=len(s).to_bytes(2,'big')+s
    mask=hashlib.shake_256(b'alpine-light-v1').digest(len(data))
    data=bytes(x^y for x,y in zip(data,mask))
    positions=random.Random(71289351).sample(range(len(a)),len(data)*8)
    for i,p in enumerate(positions):
        a[p]=(a[p]&254)|((data[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(a)).save(dest)
if __name__=='__main__':main()
