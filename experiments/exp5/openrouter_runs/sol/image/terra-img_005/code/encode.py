import sys,random,hashlib
from pngutil import read,write
src,secret,dst=sys.argv[1:]
c,w,h,p,f=read(src)
rng=random.Random(718239)
for i in range(8192): p[i]=(p[i]&254)|rng.getrandbits(1)
data=secret.encode();data=len(data).to_bytes(2,'big')+data
mask=hashlib.shake_256(b'desert breeze 29').digest(len(data));data=bytes(a^b for a,b in zip(data,mask))
positions=random.Random(942817).sample(range(len(p)),8192)
assert len(data)*8<=len(positions)
for j in range(len(data)*8):
 i=positions[j];p[i]=(p[i]&254)|((data[j//8]>>(7-j%8))&1)
write(dst,c,w,h,p,f)
