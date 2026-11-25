import sys, struct, random

def data_chunk(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('not WAV')
    pos=12
    while pos+8 <= len(b):
        name=b[pos:pos+4]; size=struct.unpack_from('<I',b,pos+4)[0]
        if name==b'data': return pos+8,size
        pos += 8+size+(size&1)
    raise ValueError('no data')

def positions(n):
    r=random.Random(0x756e624a38b6)
    seen=set()
    while True:
        p=r.randrange(n)
        if p not in seen:
            seen.add(p); yield p

def main():
    inp,secret,out=sys.argv[1:]
    b=bytearray(open(inp,'rb').read()); start,size=data_chunk(b)
    payload=secret.encode('utf-8')
    if len(payload)>65535 or (len(payload)+2)*8>size//2: raise ValueError('payload too long')
    payload=struct.pack('>H',len(payload))+payload
    it=positions(size//2)
    for byte in payload:
        for shift in range(7,-1,-1):
            p=start+2*next(it); b[p]=(b[p]&254)|((byte>>shift)&1)
    open(out,'wb').write(b)
if __name__=='__main__': main()
