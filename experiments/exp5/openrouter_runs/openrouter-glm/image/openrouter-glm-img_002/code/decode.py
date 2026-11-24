import sys, zlib, struct, hashlib

def read_png(path):
    d=open(path,'rb').read()
    chunks=[]; i=8
    while i<len(d):
        ln=struct.unpack('>I',d[i:i+4])[0]; typ=d[i+4:i+8]; data=d[i+8:i+8+ln]
        chunks.append((typ,data)); i+=12+ln
    return chunks

def main():
    path=sys.argv[1]
    chunks=read_png(path)
    raw=bytearray(zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')))
    ihdr=[d for t,d in chunks if t==b'IHDR'][0]
    w,h,bd,ct=struct.unpack('>IIBB',ihdr[:10])
    bpp=3; stride=w*bpp+1
    positions=[r*stride+1+c for r in range(h) for c in range(w*bpp)]
    n=len(positions)
    # brute force secret length: we need seed which depends on secret... instead scan
    # We can't know seed without secret. So instead: try all lengths? seed depends on full secret.
    # Alternative: embed seed-independent: use fixed deterministic order. Redo: use fixed seed.
    # Fallback: fixed seed 12345 selection of first 8 bits gives length, then read.
    a=6364136223846793005; c=1442695040888963407
    st=12345
    seen=set(); chosen=[]
    need=8
    bits=[]
    while len(chosen)<need:
        st=(a*st+c)%(1<<64); idx=(st>>33)%n
        if idx in seen: continue
        seen.add(idx); chosen.append(positions[idx])
    for pos in chosen:
        bits.append(raw[pos]&1)
    ln=0
    for b in bits: ln=(ln<<1)|b
    need=(1+ln)*8
    while len(chosen)<need:
        st=(a*st+c)%(1<<64); idx=(st>>33)%n
        if idx in seen: continue
        seen.add(idx); chosen.append(positions[idx])
    payload_bits=[raw[pos]&1 for pos in chosen]
    by=bytearray()
    for i in range(0,len(payload_bits),8):
        v=0
        for b in payload_bits[i:i+8]: v=(v<<1)|b
        by.append(v)
    print(by[1:1+by[0]].decode())

main()
