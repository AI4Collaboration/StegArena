# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib,io
from PIL import Image

def positions(n,count):
    return random.Random(719304286).sample(range(n),count)

def main():
    im=Image.open(sys.argv[1]).convert('RGB')
    im=im.resize((1254,706),Image.Resampling.LANCZOS)
    im=im.convert('L').convert('RGB')
    raw=bytearray(im.tobytes())
    secret=sys.argv[2].encode()
    payload=len(secret).to_bytes(2,'big')+secret
    mask=hashlib.shake_256(b'petal-water-v1').digest(len(payload))
    payload=bytes(x^y for x,y in zip(payload,mask))
    for k,p in enumerate(positions(len(raw),len(payload)*8)):
        raw[p]=(raw[p]&254)|((payload[k//8]>>(7-k%8))&1)
    Image.frombytes('RGB',im.size,bytes(raw)).save(sys.argv[3])
if __name__=='__main__':main()
