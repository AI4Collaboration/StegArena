import sys, struct, random

def data_chunk(buf):
    if buf[:4]!=b'RIFF' or buf[8:12]!=b'WAVE': raise ValueError('not wav')
    p=12
    while p+8<=len(buf):
        n=struct.unpack_from('<I',buf,p+4)[0]
        if buf[p:p+4]==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data')

def positions(n,k):
    r=random.Random(451731); return [r.randrange(n//2) for _ in range(k)]

def main():
    src, secret, dst=sys.argv[1:]
    b=bytearray(open(src,'rb').read()); start,n=data_chunk(b)
    s=secret.encode(); payload=struct.pack('>H',len(s))+s
    bits=[(v>>i)&1 for v in payload for i in range(7,-1,-1)]
    for pos,bit in zip(positions(n,len(bits)),bits):
        idx=start+pos*2; b[idx]=(b[idx]&254)|bit
    open(dst,'wb').write(b)
if __name__=='__main__': main()
