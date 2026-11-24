import sys,struct,random
b=open(sys.argv[1],'rb').read(); pos=12
while pos+8<=len(b):
    tag=b[pos:pos+4]; size=struct.unpack_from('<I',b,pos+4)[0]
    if tag==b'data': start=pos+8; break
    pos+=8+size+(size&1)
else: raise ValueError('missing data')
rng=random.Random(6814522391)
seen=set()
def next_byte():
    value=0
    for _ in range(8):
        p=rng.randrange(size//2)
        while p in seen: p=rng.randrange(size//2)
        seen.add(p)
        value=(value<<1)|(b[start+2*p]&1)
    return value
n=(next_byte()<<8)|next_byte()
print(bytes(next_byte() for _ in range(n)).decode())
