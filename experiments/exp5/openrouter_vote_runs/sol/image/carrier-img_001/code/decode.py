# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
raw=Image.open(sys.argv[1]).convert('RGB').tobytes()
# Sampling uses a constant prefix independent of payload length.
rng=random.Random(719304286)
# random.sample changes algorithms at large lengths, but both expected sizes
# are in the same selection regime for this image.
def extract(n):
    pos=random.Random(719304286).sample(range(len(raw)),n*8)
    b=bytearray(n)
    for k,p in enumerate(pos): b[k//8]|=(raw[p]&1)<<(7-k%8)
    return bytes(x^y for x,y in zip(b,hashlib.shake_256(b'petal-water-v1').digest(n)))
n=int.from_bytes(extract(2),'big')
print(extract(n+2)[2:].decode())
