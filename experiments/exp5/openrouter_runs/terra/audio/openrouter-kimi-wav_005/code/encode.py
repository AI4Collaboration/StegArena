import sys, wave, random, hashlib

def positions(n, k):
    return random.Random(914062918473).sample(range(n), k)
def mask(n):
    out=b''; i=0
    while len(out)<n:
        out+=hashlib.sha256(b'audio-message-v1'+i.to_bytes(4,'big')).digest(); i+=1
    return out[:n]
def data_offset(b):
    p=12
    while p+8<=len(b):
        name=b[p:p+4]; n=int.from_bytes(b[p+4:p+8], 'little')
        if name==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('missing data chunk')

src, secret, dst=sys.argv[1:]
b=bytearray(open(src,'rb').read())
o,n=data_offset(b)
with wave.open(src,'rb') as w:
    width=w.getsampwidth()
if width<2: raise ValueError('requires 16-bit or larger PCM')
s=secret.encode(); raw=len(s).to_bytes(2,'big')+s
raw=bytes(a^c for a,c in zip(raw,mask(len(raw))))
bits=[(x>>i)&1 for x in raw for i in range(7,-1,-1)]
# A fixed prefix of the same random stream is used for both the length and payload.
r=random.Random(914062918473); used=set()
for bit in bits:
    while True:
        j=r.randrange(n//width)
        if j not in used: used.add(j); break
    pos=o+j*width; b[pos]=(b[pos]&254)|bit
open(dst,'wb').write(b)
