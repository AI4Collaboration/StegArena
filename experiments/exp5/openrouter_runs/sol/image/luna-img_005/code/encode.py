# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    im=Image.open(sys.argv[1]).convert('RGB')
    raw=bytearray(im.tobytes())
    msg=sys.argv[2].encode()
    payload=len(msg).to_bytes(2,'big')+msg
    positions=random.Random(813471).sample(range(len(raw)),len(payload)*8)
    for i,pos in enumerate(positions):
        bit=(payload[i//8]>>(7-i%8))&1
        raw[pos]=(raw[pos]&254)|bit
    Image.frombytes('RGB',im.size,bytes(raw)).save(sys.argv[3])
if __name__=='__main__': main()
