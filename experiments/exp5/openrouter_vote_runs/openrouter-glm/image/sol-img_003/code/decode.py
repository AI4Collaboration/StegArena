import sys, zlib, struct, random

CAP = 4096

def main():
    d = open(sys.argv[1],'rb').read()
    chunks=[]; i=8
    while i < len(d):
        ln = struct.unpack('>I', d[i:i+4])[0]
        typ = d[i+4:i+8]
        chunks.append((typ, d[i+8:i+8+ln]))
        i += 12+ln
        if typ==b'IEND': break
    ihdr = chunks[0][1]
    w,h,bd,ct = struct.unpack('>IIBB', ihdr[:10])
    raw = zlib.decompress(b''.join([c for t,c in chunks if t==b'IDAT']))
    stride = w*3+1
    n = w*h*3
    total = 16 + CAP*8
    rng = random.Random(1337)
    pos = set()
    while len(pos) < total:
        pos.add(rng.randrange(n))
    pos = sorted(pos)
    bits = [ (raw[(p//(w*3))*stride + 1 + p%(w*3)]) & 1 for p in pos ]
    length = 0
    for b in bits[:16]: length = (length<<1)|b
    data = bytearray()
    for i in range(length):
        v=0
        for b in bits[16+i*8:16+(i+1)*8]: v=(v<<1)|b
        data.append(v)
    print(data.decode('utf-8'))

main()
