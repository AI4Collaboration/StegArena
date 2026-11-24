import sys, random, struct

def data_range(b):
    p=12
    while p+8<=len(b):
        name=b[p:p+4]; n=int.from_bytes(b[p+4:p+8],'little')
        if name==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data chunk')

src, secret, dst=sys.argv[1:]
b=bytearray(open(src,'rb').read()); start,n=data_range(b)
s=secret.encode(); payload=len(s).to_bytes(2,'big')+s
positions=random.Random(73420856291).sample(range(n//2),len(payload)*8)
for i,pos in enumerate(positions):
    bit=(payload[i//8]>>(7-i%8))&1
    j=start+2*pos; b[j]=(b[j]&254)|bit
open(dst,'wb').write(b)
