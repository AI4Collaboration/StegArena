# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
# sample must use a fixed length to maintain prefix stability
rng=random.Random(73142019)
# encoder samples using sample, thus read candidate lengths
for length in range(1,1025):
    k=(length+2)*8
    if k>len(data):break
    ps=random.Random(73142019).sample(range(len(data)),k)
    out=bytearray(length+2)
    for j,p in enumerate(ps):out[j//8]|=(data[p]&1)<<(7-j%8)
    mask=hashlib.shake_256(b'petal-stream-v1').digest(len(out))
    out=bytes(a^b for a,b in zip(out,mask))
    if int.from_bytes(out[:2],'big')==length:
        try:
            s=out[2:].decode()
        except UnicodeDecodeError:continue
        print(s)
        break
else:raise ValueError('No payload')
