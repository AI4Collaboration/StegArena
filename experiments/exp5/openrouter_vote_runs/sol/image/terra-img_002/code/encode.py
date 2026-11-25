import sys,random,hashlib
from pngutil import load,save
hdr,p=load(sys.argv[1]);s=sys.argv[2].encode();payload=len(s).to_bytes(2,'big')+s
r=random.Random(398612);loc=r.sample(range(len(p)),len(payload)*8)
mask=hashlib.shake_256(b'landscape-water').digest(len(payload))
for i,k in enumerate(loc):
 bit=((payload[i//8]^mask[i//8])>>(7-i%8))&1;p[k]=(p[k]&254)|bit
save(sys.argv[3],hdr,p)
