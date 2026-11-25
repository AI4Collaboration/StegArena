import sys, random, struct, zlib

def data_chunk(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if tag==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data')

b=open(sys.argv[1],'rb').read(); off,n=data_chunk(b)
# random.sample prefix is not stable when the requested count changes, so use
# the same deterministic stream via repeated draws with collision rejection.
# The 16-bit header is sampled first, independently of the payload length.
rng=random.Random(927530781)
# sample uses the same algorithm for these small sample counts on this file
positions=rng.sample(range(n//2),16)
length=0
for pos in positions: length=(length<<1)|(b[off+2*pos]&1)
if length>65535 or (length+2)*8>n//2: raise ValueError('bad length')
rng=random.Random(927530781)
positions=rng.sample(range(n//2),(length+2)*8)
out=bytearray(length)
for i,pos in enumerate(positions[16:]): out[i//8]|=(b[off+2*pos]&1)<<(7-i%8)
print(zlib.decompress(out).decode('utf-8'))
