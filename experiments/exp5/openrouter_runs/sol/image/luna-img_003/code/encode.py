# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def positions(n,count):
    return random.Random(58319027).sample(range(n),count)
def main():
    src,secret,out=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    data=bytearray(im.tobytes())
    msg=secret.encode()
    payload=len(msg).to_bytes(2,'big')+msg
    mask=hashlib.shake_256(b'landscape-palette-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    for i,p in enumerate(positions(len(data),len(payload)*8)):
        data[p]=(data[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(out)
if __name__=='__main__':main()
