# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
a=im.tobytes()
r=random.Random(831790421)
# random.sample depends on sample size, so regenerate once length is known
for n in range(0,1025):
    pos=r.sample(range(len(a)),(n+2)*8)
    r.seed(831790421)
    head=0
    for x in pos[:16]:head=(head<<1)|(a[x]&1)
    if head!=n:continue
    out=bytearray()
    for i in range(16,len(pos),8):
        v=0
        for x in pos[i:i+8]:v=(v<<1)|(a[x]&1)
        out.append(v)
    try:
        s=out.decode()
        if s.startswith('flag{') and s.endswith('}'):print(s);break
    except UnicodeDecodeError:pass
else:raise ValueError('No message')
