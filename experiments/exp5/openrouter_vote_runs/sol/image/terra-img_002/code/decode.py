import sys,random,hashlib
from pngutil import load
_,p=load(sys.argv[1]);r=random.Random(398612)
# sample length depends on count; use fixed total derived from header search
for size in range(2,1026):
 loc=r.sample(range(len(p)),size*8) if False else random.Random(398612).sample(range(len(p)),size*8)
 mask=hashlib.shake_256(b'landscape-water').digest(size);v=bytearray(size)
 for i,k in enumerate(loc):v[i//8]|=(p[k]&1)<<(7-i%8)
 v=bytes(a^b for a,b in zip(v,mask))
 if int.from_bytes(v[:2],'big')==size-2:
  try: print(v[2:].decode());break
  except UnicodeDecodeError:pass
else:raise ValueError('No payload')
