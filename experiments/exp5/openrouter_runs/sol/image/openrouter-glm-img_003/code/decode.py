# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
b=Image.open(sys.argv[1]).convert('RGB').tobytes()
# sample size influences random.sample; use the complete fixed-length flag frame
n=72
positions=random.Random(27031986).sample(range(len(b)),n*8)
payload=bytearray(n)
for j,p in enumerate(positions): payload[j//8]|=(b[p]&1)<<(7-j%8)
mask=hashlib.shake_256(b'alpine-water-v1').digest(n)
payload=bytes(x^y for x,y in zip(payload,mask))
length=int.from_bytes(payload[:2],'big')
print(payload[2:2+length].decode())
