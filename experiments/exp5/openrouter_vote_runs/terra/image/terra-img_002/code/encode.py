import sys,struct,re,zlib,hashlib,random
from pngutil import load,save
src,secret,dst=sys.argv[1:]
if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): payload=b'F'+bytes.fromhex(secret[5:-1])
else:payload=b'T'+zlib.compress(secret.encode())
data=struct.pack('>H',len(payload))+payload
header,pix,filters=load(src);rng=random.Random(9523478901);indices=rng.sample(range(len(pix)),len(data)*8)
mask=hashlib.shake_256(b'image texture encoding').digest(len(data));data=bytes(a^b for a,b in zip(data,mask))
for i,bit in zip(indices,(b>>j&1 for b in data for j in range(7,-1,-1))):pix[i]=(pix[i]&254)|bit
save(dst,header,pix,filters)
