import sys, random, struct, zlib

def data_chunk(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if tag==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('missing data')

b=open(sys.argv[1],'rb').read(); start,size=data_chunk(b)
# random.sample depends on requested sample size; regenerate once length is known by using a fixed pool size.
# The length is obtained by trying the bounded set of possible message lengths.
for n in range(0,4097):
    count=(n+6)*8
    if count>size//2: break
    positions=random.Random(14608873671511).sample(range(size//2),count)
    def read(offset, length):
        out=bytearray()
        for j in range(offset,offset+length*8,8):
            x=0
            for p in positions[j:j+8]: x=(x<<1)|(b[start+2*p]&1)
            out.append(x)
        return bytes(out)
    if int.from_bytes(read(0,2),'big')!=n: continue
    payload=read(16,n); crc=int.from_bytes(read(16+n*8,4),'big')
    if zlib.crc32(payload)==crc:
        print(payload.decode('utf-8')); break
else: raise ValueError('message not found')
