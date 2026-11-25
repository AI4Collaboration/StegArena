import sys, struct, random, hashlib

def data_range(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12; fmt=None
    while p+8<=len(b):
        kind=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]; start=p+8
        if kind==b'fmt ': fmt=struct.unpack_from('<HHIIHH',b,start)
        if kind==b'data':
            if not fmt or fmt[0]!=1 or fmt[5]!=16: raise ValueError('requires 16-bit PCM')
            return start,n
        p=start+n+(n&1)
    raise ValueError('missing data')

def stream(n):
    return b''.join(hashlib.sha256(b'audio-payload-v1'+i.to_bytes(4,'big')).digest() for i in range((n+31)//32))[:n]

def positions(n):
    r=random.Random(0x73616d706c652d7661); seen=set()
    while True:
        v=r.randrange(n)
        if v not in seen:
            seen.add(v); yield v

if __name__=='__main__':
    inp,secret,out=sys.argv[1:]; b=bytearray(open(inp,'rb').read()); start,n=data_range(b)
    s=secret.encode(); assert len(s)<65536
    payload=struct.pack('>H',len(s))+s
    payload=bytes(x^y for x,y in zip(payload,stream(len(payload))))
    assert len(payload)*8<=n//2
    pos=positions(n//2)
    for byte in payload:
        for j in range(7,-1,-1):
            i=start+2*next(pos); b[i]=(b[i]&254)|((byte>>j)&1)
    open(out,'wb').write(b)
