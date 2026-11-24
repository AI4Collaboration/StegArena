# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
b=bytearray(im.tobytes())
# Refresh the low-bit plane before embedding.
noise=random.Random(773491)
for i in range(min(16384,len(b))):
    b[i]=(b[i]&254)|noise.getrandbits(1)
payload=sys.argv[2].encode()
payload=len(payload).to_bytes(2,'big')+payload
rng=random.Random(91278643)
positions=rng.sample(range(len(b)),len(payload)*8)
for j,p in enumerate(positions):
    bit=(payload[j//8]>>(7-j%8))&1
    if b[p]&1 != bit:
        b[p]+= 1 if b[p]==0 else -1 if b[p]==255 else rng.choice([-1,1])
Image.frombytes('RGB',im.size,bytes(b)).save(sys.argv[3])
