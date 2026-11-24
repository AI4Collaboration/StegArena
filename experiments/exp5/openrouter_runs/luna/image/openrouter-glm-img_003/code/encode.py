import sys
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB')
data=secret.encode()+b'\0'
bits=''.join(f'{x:08b}' for x in data)
p=list(im.getdata())
if len(bits)>len(p)*3: raise ValueError('too long')
q=[]; j=0
for px in p:
 a=list(px)
 for k in range(3):
  if j<len(bits): a[k]=(a[k]&254)|int(bits[j]); j+=1
 q.append(tuple(a))
im.putdata(q); im.save(out)
