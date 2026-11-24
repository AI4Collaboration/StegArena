# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def positions(n):
    return random.Random(73194261).sample(range(n),8192)

def main():
    src,secret,dst=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    im=im.quantize(colors=256).convert('RGB')
    data=bytearray(im.tobytes())
    msg=secret.encode()
    payload=len(msg).to_bytes(2,'big')+msg
    payload+=hashlib.sha256(msg).digest()[:8]
    bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
    for p,b in zip(positions(len(data)),bits):
        data[p]=(data[p]&254)|b
    Image.frombytes('RGB',im.size,bytes(data)).save(dst)
if __name__=='__main__': main()
