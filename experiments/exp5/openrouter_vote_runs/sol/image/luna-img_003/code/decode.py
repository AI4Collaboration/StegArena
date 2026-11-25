# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
raw=Image.open(sys.argv[1]).convert('RGB').tobytes()
# Sample uses the same prefix regardless of requested length.
rng=random.Random(391057263)
# random.sample's selection strategy varies by size; reproduce encoder sizes.
for length in range(1,1025):
    ps=random.Random(391057263).sample(range(len(raw)),(length+2)*8)
    hdr=0
    for p in ps[:16]:hdr=(hdr<<1)|(raw[p]&1)
    if hdr!=length:continue
    out=bytearray()
    for j in range(16,len(ps),8):
        x=0
        for p in ps[j:j+8]:x=(x<<1)|(raw[p]&1)
        out.append(x)
    try:
        text=out.decode()
    except UnicodeDecodeError:continue
    print(text)
    break
else:raise ValueError('No message')
