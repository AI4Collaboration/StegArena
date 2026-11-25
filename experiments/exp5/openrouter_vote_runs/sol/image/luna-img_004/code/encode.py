# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
import io
from PIL import Image

def encode(src,secret,dst):
    im=Image.open(src).convert('RGB'); im=im.crop((300,100,1500,850)).resize((960,600),Image.Resampling.LANCZOS)
    buf=io.BytesIO(); im.save(buf,format="JPEG",quality=90); buf.seek(0); im=Image.open(buf).convert("RGB")
    data=bytearray(im.tobytes())
    raw=secret.encode()
    payload=len(raw).to_bytes(2,'big')+raw
    mask=hashlib.shake_256(b'landscape-texture-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    positions=random.Random(8173291).sample(range(len(data)),len(payload)*8)
    for n,p in enumerate(positions):
        data[p]=(data[p]&254)|((payload[n//8]>>(7-n%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(dst)
if __name__=='__main__':encode(*sys.argv[1:])
