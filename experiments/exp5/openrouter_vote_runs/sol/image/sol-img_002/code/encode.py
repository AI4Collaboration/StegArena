import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); im=im.resize((1600,900),Image.Resampling.LANCZOS); a=bytearray(im.tobytes())
s=sys.argv[2]
if not(s.startswith('flag{') and s.endswith('}')): raise ValueError('Expected flag')
p=bytes.fromhex(s[5:-1]); p=len(p).to_bytes(1,'big')+p
r=random.Random(90219485); positions=r.sample(range(len(a)),2048)
for j in range(len(p)*8):
 k=positions[j]; bit=(p[j//8]>>(7-j%8))&1
 if a[k]%2!=bit: a[k]+=1 if a[k]<255 else -1
Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
