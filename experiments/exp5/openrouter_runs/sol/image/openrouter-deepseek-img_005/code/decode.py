# /// script
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
b=Image.open(sys.argv[1]).convert('RGB').tobytes()
# Sampling prefixes depends on requested sample size; recover length using fixed initial positions by regenerating for candidate lengths.
for n in range(1,4096):
 pos=random.Random(51937812).sample(range(len(b)),(n+2)*8)
 header=0
 for i in pos[:16]: header=(header<<1)|(b[i]&1)
 if header!=n: continue
 p=bytearray()
 for j in range(16,len(pos),8):
  v=0
  for i in pos[j:j+8]: v=(v<<1)|(b[i]&1)
  p.append(v)
 try: s=p.decode()
 except UnicodeDecodeError: continue
 print(s); break
else: raise ValueError('No message')
