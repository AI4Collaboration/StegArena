import sys, struct, zlib
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
w,h=im.size
raw=secret.encode()
payload=b'SEC1'+struct.pack('>I',len(raw))+raw
bits=''.join(f'{b:08b}' for b in payload)
p=im.load(); n=0
for y in range(h):
 for x in range(w):
  if n>=len(bits): break
  r,g,b=p[x,y]; p[x,y]=(r,g,(b&254)|int(bits[n])); n+=1
 if n>=len(bits): break
if n<len(bits): raise ValueError('image too small')
im.save(dst,'PNG',compress_level=9)
