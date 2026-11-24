import sys, zlib, struct

def read_png(path):
    d=open(path,'rb').read()
    pos=8; chunks=[]
    while pos<len(d):
        ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; data=d[pos+8:pos+8+ln]
        chunks.append((typ,data))
        pos+=12+ln
    return chunks

def write_png(path, chunks):
    out=b'\x89PNG\r\n\x1a\n'
    for typ,data in chunks:
        out+=struct.pack('>I',len(data))+typ+data+struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
    open(path,'wb').write(out)

inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
chunks = read_png(inp)
newchunks=[]
for typ,data in chunks:
    if typ==b'IDAT':
        raw = zlib.decompress(data)
        # find a run of >= len(secret)+8 zero bytes in the raw stream
        need = len(secret)+8
        run = 0; start = -1
        i = 0
        while i < len(raw):
            if raw[i] == 0:
                run += 1
                if run >= need and start < 0:
                    pass
            else:
                if run >= need and start < 0:
                    start = i - run
                run = 0
            i += 1
        if run >= need and start < 0:
            start = len(raw)-run
        if start < 0:
            raise SystemExit('no zero run found')
        newraw = raw[:start] + b'\x00'*4 + secret + b'\x00'*4 + raw[start+need:]
        data = zlib.compress(newraw, 9)
    newchunks.append((typ,data))
write_png(outp, newchunks)
