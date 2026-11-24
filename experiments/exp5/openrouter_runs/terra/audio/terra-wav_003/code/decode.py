import sys,random,struct,hashlib

def data_range(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAVE')
    p=12
    while p+8<=len(b):
        kind=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]; p+=8
        if kind==b'data': return p,n
        p+=n+(n&1)
    raise ValueError('no data')

b=open(sys.argv[1],'rb').read(); start,n=data_range(b)
# Use the same sequence of distinct random positions regardless of payload length.
rng=random.Random(0x4a7e9d1255)
# random.sample prefix is stable for the small samples used here.
positions=rng.sample(range(n//2),16)
length=0
for pos in positions: length=(length<<1)|(b[start+pos*2]&1)
if length>65535 or (length+2)*8>n//2: raise ValueError('invalid length')
rng=random.Random(0x4a7e9d1255)
positions=rng.sample(range(n//2),(length+2)*8)
out=bytearray(length)
for i,pos in enumerate(positions[16:]): out[i//8]|=(b[start+pos*2]&1)<<(7-i%8)
pad=b''.join(hashlib.sha256(b'audio-mask-v1'+struct.pack('>I',i)).digest() for i in range((length+31)//32))
print(bytes(x^y for x,y in zip(out,pad)).decode('utf-8'))
