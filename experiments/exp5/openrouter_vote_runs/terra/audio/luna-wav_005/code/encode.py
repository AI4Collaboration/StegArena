import sys, random, struct

def data_chunk(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        name=b[p:p+4]; size=struct.unpack_from('<I',b,p+4)[0]
        if name==b'data': return p+8,size
        p+=8+size+(size&1)
    raise ValueError('no data')

def main():
    inp, secret, out = sys.argv[1:]
    payload=secret.encode('utf-8')
    if len(payload)>65535: raise ValueError('secret too long')
    payload=struct.pack('>H',len(payload))+payload
    b=bytearray(open(inp,'rb').read()); start,size=data_chunk(b)
    rng=random.Random(0x71834a91c5b2f31d)
    positions=rng.sample(range(size//2),len(payload)*8)
    for i,pos in enumerate(positions):
        bit=(payload[i//8]>>(7-i%8))&1
        j=start+2*pos; b[j]=(b[j]&254)|bit
    open(out,'wb').write(b)
if __name__=='__main__': main()
