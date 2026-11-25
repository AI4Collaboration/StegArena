# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def positions(n,k):
    return random.Random(883712904).sample(range(n),8192)[:k]

def main():
    im=Image.open(sys.argv[1]).convert('RGB').resize((1536,864))
    data=bytearray(im.tobytes())
    msg=sys.argv[2].encode()
    payload=len(msg).to_bytes(2,'big')+msg
    for p,i in zip(positions(len(data),len(payload)*8),range(len(payload)*8)):
        data[p]=(data[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(sys.argv[3])
if __name__=='__main__': main()
