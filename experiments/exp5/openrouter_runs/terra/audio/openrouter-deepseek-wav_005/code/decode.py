import sys, random
b=open(sys.argv[1],'rb').read(); p=12
while p+8<=len(b):
    name=b[p:p+4]; n=int.from_bytes(b[p+4:p+8],'little')
    if name==b'data': start=p+8; break
    p+=8+n+(n&1)
else: raise ValueError('no data chunk')
# random.sample prefix is not stable across differing sample lengths; derive length using the first 16 draws instead.
r=random.Random(73420856291)
# The encoder uses sample, whose sequence for this population uses independent draws with rejection.
seen=set()
def getbit():
    while True:
        pos=r.randrange(n//2)
        if pos not in seen:
            seen.add(pos); return b[start+2*pos]&1
def getbyte():
    x=0
    for _ in range(8): x=(x<<1)|getbit()
    return x
length=(getbyte()<<8)|getbyte()
if length>4096: raise ValueError('invalid length')
s=bytes(getbyte() for _ in range(length))
print(s.decode())
