# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB')
import io
buf=io.BytesIO(); im.save(buf,format='JPEG',quality=92); buf.seek(0); im=Image.open(buf).convert('RGB')
data=bytearray(im.tobytes())
payload=secret.encode(); payload=len(payload).to_bytes(2,'big')+payload
rng=random.Random(582091734)
positions=rng.sample(range(len(data)),65536)
for i in range(len(payload)*8):
 p=positions[i]; bit=(payload[i//8]>>(7-i%8))&1
 data[p]=(data[p]&254)|bit
Image.frombytes('RGB',im.size,bytes(data)).save(out)
