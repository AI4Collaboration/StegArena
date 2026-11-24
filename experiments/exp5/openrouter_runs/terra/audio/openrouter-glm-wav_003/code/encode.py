import sys, struct, random

def data_bounds(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        typ=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if typ==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data chunk')

def main():
    inp,secret,out=sys.argv[1:]
    payload=secret.encode('utf-8')
    if len(payload)>65535: raise ValueError('secret too long')
    payload=struct.pack('>H',len(payload))+payload
    b=bytearray(open(inp,'rb').read()); start,n=data_bounds(b)
    rng=random.Random(813216908)
    positions=rng.sample(range(n//2),len(payload)*8)
    for i,pos in enumerate(positions):
        bit=(payload[i//8]>>(7-i%8))&1
        j=start+2*pos; b[j]=(b[j]&254)|bit
    open(out,'wb').write(b)
if __name__=='__main__': main()
