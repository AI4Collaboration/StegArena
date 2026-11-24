import sys, random, struct, zlib
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
w,h=im.size
payload=secret.encode()
bits=''.join(f'{b:08b}' for b in struct.pack('>I',len(payload))+payload)
# Deterministic pseudorandom positions spread over image, use second channel LSB.
r=random.Random(0x51a7)
idx=list(range(w*h)); r.shuffle(idx)
if len(bits)>len(idx): raise SystemExit('cover too small')
pix=list(im.getdata())
for i,bit in zip(idx,bits):
 x,y=divmod(i,w)
 p=list(pix[i]); p[1]=(p[1]&254)|int(bit); pix[i]=tuple(p)
out=Image.new('RGB',(w,h)); out.putdata(pix); out.save(dst,format='PNG',optimize=True)
