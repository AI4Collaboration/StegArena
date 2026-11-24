import sys, struct, random

def data_chunk(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    pos=12
    while pos+8<=len(b):
        tag=b[pos:pos+4]; size=struct.unpack_from('<I',b,pos+4)[0]
        if tag==b'data': return pos+8,size
        pos+=8+size+(size&1)
    raise ValueError('missing data')

src,secret,out=sys.argv[1:]
b=bytearray(open(src,'rb').read()); start,size=data_chunk(b)
payload=secret.encode(); assert len(payload)<65536
payload=struct.pack('>H',len(payload))+payload
rng=random.Random(6814522391)
# One low bit per widely scattered 16-bit PCM sample
positions=[]
seen=set()
while len(positions)<len(payload)*8:
    p=rng.randrange(size//2)
    if p not in seen: seen.add(p); positions.append(p)
for i,pos in enumerate(positions):
    bit=(payload[i//8]>>(7-i%8))&1
    j=start+2*pos
    b[j]=(b[j]&254)|bit
open(out,'wb').write(b)
