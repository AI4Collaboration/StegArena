import sys, struct, random, zlib

def data_chunk(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        name=b[p:p+4]; size=struct.unpack_from('<I',b,p+4)[0]
        if name==b'data': return p+8,size
        p+=8+size+(size&1)
    raise ValueError('no data')

def main():
    src,secret,dst=sys.argv[1:]
    b=bytearray(open(src,'rb').read()); start,size=data_chunk(b)
    payload=secret.encode(); packet=struct.pack('>H',len(payload))+payload+struct.pack('>I',zlib.crc32(payload))
    bits=[(x>>i)&1 for x in packet for i in range(7,-1,-1)]
    rng=random.Random(892355410)
    positions=[]; seen=set()
    while len(positions)<len(bits):
        x=rng.randrange(size//2)
        if x not in seen: seen.add(x); positions.append(x)
    for pos,bit in zip(positions,bits):
        i=start+2*pos; b[i]=(b[i]&254)|bit
    open(dst,'wb').write(b)
if __name__=='__main__': main()
