import sys, random, struct, zlib

def data_chunk(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8 <= len(b):
        tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if tag==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('missing data')

src,secret,dst=sys.argv[1:]
b=bytearray(open(src,'rb').read()); start,size=data_chunk(b)
payload=secret.encode('utf-8'); packet=struct.pack('>H',len(payload))+payload+struct.pack('>I',zlib.crc32(payload))
bits=[(x>>i)&1 for x in packet for i in range(7,-1,-1)]
positions=random.Random(14608873671511).sample(range(size//2),len(bits))
for i,bit in zip(positions,bits):
    p=start+2*i; b[p]=(b[p]&254)|bit
open(dst,'wb').write(b)
