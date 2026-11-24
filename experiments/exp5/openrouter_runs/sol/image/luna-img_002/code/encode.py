# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib,os
from PIL import Image

def positions(n,k):
    return random.Random(921734).sample(range(n),k)

def main():
    im=Image.open(sys.argv[1]).convert('RGB')
    im=im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS)
    a=bytearray(im.tobytes())
    msg=sys.argv[2].encode()
    payload=len(msg).to_bytes(2,'big')+msg
    mask=hashlib.shake_256(b'landscape pixel stream v1').digest(len(payload))
    payload=bytes(x^y for x,y in zip(payload,mask))
    for i,p in enumerate(positions(len(a),len(payload)*8)):
        a[p]=(a[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
if __name__=='__main__': main()
