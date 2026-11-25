import sys, struct, random

def data_region(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        tag=b[p:p+4]; size=struct.unpack_from('<I',b,p+4)[0]
        if tag==b'data': return p+8, min(size,len(b)-p-8)
        p+=8+size+(size&1)
    raise ValueError('no data')

def main():
    inp,secret,out=sys.argv[1:]
    payload=secret.encode('utf-8')
    if len(payload)>65535: raise ValueError('too long')
    payload=struct.pack('>H',len(payload))+payload
    b=bytearray(open(inp,'rb').read()); start,size=data_region(b)
    n=size//2
    # Fixed, uniformly scattered 16-bit sample locations; order independent of message length.
    rng=random.Random(2025041928)
    used=set()
    for byte in payload:
        for bit in range(7,-1,-1):
            while True:
                i=rng.randrange(n)
                if i not in used: used.add(i); break
            p=start+2*i
            b[p]=(b[p]&254)|((byte>>bit)&1)
    open(out,'wb').write(b)
if __name__=='__main__': main()
