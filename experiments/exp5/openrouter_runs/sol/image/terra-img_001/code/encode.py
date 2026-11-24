# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib,io
from PIL import Image

def positions(n,k):
    return random.Random(73142019).sample(range(n),k)

def main():
    im=Image.open(sys.argv[1]).convert('RGB')
    buf=io.BytesIO()
    im.save(buf,format='JPEG',quality=95)
    buf.seek(0)
    im=Image.open(buf).convert('RGB')
    data=bytearray(im.tobytes())
    s=sys.argv[2].encode()
    payload=len(s).to_bytes(2,'big')+s
    mask=hashlib.shake_256(b'petal-stream-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    for j,p in enumerate(positions(len(data),len(payload)*8)):
        data[p]=(data[p]&254)|((payload[j//8]>>(7-j%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(sys.argv[3])
if __name__=='__main__':main()
