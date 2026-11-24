import sys, zlib, struct, hashlib

def read_png(path):
    d=open(path,'rb').read()
    assert d[:8]==b'\x89PNG\r\n\x1a\n'
    chunks=[]; i=8
    while i<len(d):
        ln=struct.unpack('>I',d[i:i+4])[0]; typ=d[i+4:i+8]; data=d[i+8:i+8+ln]
        chunks.append((typ,data)); i+=12+ln
    return chunks

def write_png(path, chunks):
    out=b'\x89PNG\r\n\x1a\n'
    for typ,data in chunks:
        out+=struct.pack('>I',len(data))+typ+data+struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
    open(path,'wb').write(out)

def get_idat(chunks):
    return b''.join(d for t,d in chunks if t==b'IDAT')

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    secret=secret.encode()
    chunks=read_png(inp)
    idat=get_idat(chunks)
    raw=zlib.decompress(idat)
    # parse filter bytes: assume 8-bit RGB, no interlace
    # find IHDR
    ihdr=[d for t,d in chunks if t==b'IHDR'][0]
    w,h,bd,ct = struct.unpack('>IIBB',ihdr[:10])
    assert bd==8 and ct==2
    bpp=3; stride=w*bpp+1
    assert len(raw)==stride*h
    # build index list of candidate byte positions (pixel bytes only, skip filter bytes)
    positions=[r*stride+1+c for r in range(h) for c in range(w*bpp)]
    # PRNG selection
    seed=12345
    n=len(positions)
    payload=bytes([len(secret)])+secret
    # simple LCG shuffle selection of len(payload)*8 positions
    a=6364136223846793005; c=1442695040888963407
    st=seed
    chosen=[]
    seen=set()
    while len(chosen)<len(payload)*8:
        st=(a*st+c)%(1<<64); idx=(st>>33)%n
        if idx in seen: continue
        seen.add(idx); chosen.append(positions[idx])
    raw=bytearray(raw)
    for i,pos in enumerate(chosen):
        bit=(payload[i//8]>>(7-(i%8)))&1
        raw[pos]=(raw[pos]&0xFE)|bit
    new_idat=zlib.compress(bytes(raw),9)
    outchunks=[]
    for t,d in chunks:
        if t==b'IDAT':
            outchunks.append((b'IDAT',new_idat))
        else:
            outchunks.append((t,d))
    write_png(outp,outchunks)

main()
