# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def decode(path):
    data=Image.open(path).convert('RGB').tobytes()
    # sample uses the same sequential random draws for this small payload.
    def read(size):
        positions=random.Random(8173291).sample(range(len(data)),size*8)
        out=bytearray(size)
        for n,p in enumerate(positions):out[n//8]|=(data[p]&1)<<(7-n%8)
        mask=hashlib.shake_256(b'landscape-texture-v1').digest(size)
        return bytes(a^b for a,b in zip(out,mask))
    size=int.from_bytes(read(2),'big')
    return read(size+2)[2:].decode()
if __name__=='__main__':print(decode(sys.argv[1]))
