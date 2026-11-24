# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, hashlib, os
from PIL import Image

def positions(n):
    return random.Random(739102634).sample(range(n), 8192)

def main():
    im=Image.open(sys.argv[1]).convert('RGB')
    im=im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS)
    data=bytearray(im.tobytes())
    msg=sys.argv[2].encode()
    payload=len(msg).to_bytes(2,'big')+msg
    mask=hashlib.shake_256(b'watercolor-stream-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    assert len(payload)*8<=8192
    locs=positions(len(data))
    for i in range(len(payload)*8):
        p=locs[i]; data[p]=(data[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(sys.argv[3])
if __name__=='__main__':main()
