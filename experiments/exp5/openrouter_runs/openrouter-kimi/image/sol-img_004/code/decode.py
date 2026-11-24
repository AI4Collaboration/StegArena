# /// script
# dependencies = ["pillow"]
# ///
import sys, hashlib, random, zlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
vals=[v for p in im.getdata() for v in p]
rng=random.Random(hashlib.sha256(b'quiet-watercolor-v1').digest())
pos=rng.sample(range(len(vals)), 16)
length=int(''.join(str(vals[p]&1) for p in pos),2)
count=16+(length+4)*8
pos=rng.sample(range(len(vals)),count) if False else pos
# Continue the same deterministic sample without replacement.
pos=random.Random(hashlib.sha256(b'quiet-watercolor-v1').digest()).sample(range(len(vals)),count)
bits=''.join(str(vals[p]&1) for p in pos)
raw=int(bits,2).to_bytes(count//8,'big')
data=raw[2:2+length]
assert zlib.crc32(data).to_bytes(4,'big')==raw[2+length:6+length]
print(data.decode())
