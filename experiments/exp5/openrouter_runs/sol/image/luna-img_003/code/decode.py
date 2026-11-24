# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def main():
    data=Image.open(sys.argv[1]).convert('RGB').tobytes()
    # Sampling a fixed full permutation prefix makes payload length independent.
    def read(count):
        ps=random.Random(58319027).sample(range(len(data)),count*8)
        b=bytearray(count)
        for i,p in enumerate(ps): b[i//8]|=(data[p]&1)<<(7-i%8)
        mask=hashlib.shake_256(b'landscape-palette-v1').digest(count)
        return bytes(a^c for a,c in zip(b,mask))
    n=int.from_bytes(read(2),'big')
    print(read(n+2)[2:].decode())
if __name__=='__main__':main()
