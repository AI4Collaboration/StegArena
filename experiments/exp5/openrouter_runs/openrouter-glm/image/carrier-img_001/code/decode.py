# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.load(); w,h = im.size
    bits = []
    need = None
    for y in range(h):
        for x in range(w):
            r,g,b = px[x,y]
            for v in (b,r,g):
                bits.append(v & 1)
                if len(bits)==32 and need is None:
                    need = int(''.join(map(str,bits[:32])),2)*8+32
                if need is not None and len(bits)>=need:
                    bs = bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,need,8))
                    print(bs[4:].decode())
                    return
main()
