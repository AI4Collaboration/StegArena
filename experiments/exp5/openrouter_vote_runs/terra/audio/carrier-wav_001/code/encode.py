import sys, struct, random

def data_chunk(buf):
    if buf[:4] != b'RIFF' or buf[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(buf):
        name=buf[p:p+4]; n=struct.unpack_from('<I',buf,p+4)[0]
        if name==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data')

def positions(n, count):
    r=random.Random(7213490821); used=set(); result=[]
    for _ in range(count):
        idx=r.randrange(n//2)
        while idx in used: idx=r.randrange(n//2)
        used.add(idx); result.append(idx)
    return result

def main():
    inp,secret,out=sys.argv[1:]
    b=bytearray(open(inp,'rb').read()); start,n=data_chunk(b)
    payload=secret.encode('utf-8')
    if len(payload)>65535: raise ValueError('secret too long')
    payload=struct.pack('>H',len(payload))+payload
    for i,idx in enumerate(positions(n,len(payload)*8)):
        bit=(payload[i//8]>>(7-i%8))&1
        off=start+2*idx
        b[off]=(b[off]&254)|bit
    open(out,'wb').write(b)
if __name__=='__main__': main()
