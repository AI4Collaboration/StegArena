import sys, random, struct, zlib

def data_chunk(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if tag==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data')

src,secret,dst=sys.argv[1:]
b=bytearray(open(src,'rb').read()); off,n=data_chunk(b)
payload=zlib.compress(secret.encode('utf-8'),9)
if len(payload)>65535: raise ValueError('secret too long')
payload=struct.pack('>H',len(payload))+payload
rng=random.Random(927530781)
positions=rng.sample(range(n//2),len(payload)*8)
for i,pos in enumerate(positions):
    bit=(payload[i//8]>>(7-i%8))&1
    j=off+2*pos; b[j]=(b[j]&254)|bit
open(dst,'wb').write(b)
