import sys,random,struct,hashlib

def data_range(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAVE')
    p=12
    while p+8<=len(b):
        kind=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]; p+=8
        if kind==b'data': return p,n
        p+=n+(n&1)
    raise ValueError('no data')

src,secret,dest=sys.argv[1:]
b=bytearray(open(src,'rb').read()); start,n=data_range(b)
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('too long')
pad=b''.join(hashlib.sha256(b'audio-mask-v1'+struct.pack('>I',i)).digest() for i in range((len(payload)+31)//32))
payload=struct.pack('>H',len(payload))+bytes(x^y for x,y in zip(payload,pad))
if len(payload)*8>n//2: raise ValueError('not enough samples')
rng=random.Random(0x4a7e9d1255)
positions=rng.sample(range(n//2),len(payload)*8)
for i,pos in enumerate(positions):
    bit=(payload[i//8]>>(7-i%8))&1
    j=start+pos*2; b[j]=(b[j]&254)|bit
open(dest,'wb').write(b)
