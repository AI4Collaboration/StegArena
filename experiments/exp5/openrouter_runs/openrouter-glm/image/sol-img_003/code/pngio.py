import struct, zlib

def read_png(path):
    d = open(path,'rb').read()
    assert d[:8]==b'\x89PNG\r\n\x1a\n'
    i=8; chunks=[]; idat=b''; ihdr=None
    while i<len(d):
        ln=struct.unpack('>I',d[i:i+4])[0]
        typ=d[i+4:i+8]
        data=d[i+8:i+8+ln]
        if typ==b'IHDR': ihdr=struct.unpack('>IIBBBBB',data)
        if typ==b'IDAT': idat+=data
        else: chunks.append((typ,data))
        i+=12+ln
    w,h,bd,ct,comp,filt,inter=ihdr
    assert bd==8 and ct==2 and inter==0
    raw=zlib.decompress(idat)
    stride=w*3+1
    assert len(raw)==h*stride
    return w,h,raw,stride,chunks

def write_png(path,w,h,raw,chunks_after):
    def chunk(t,data):
        c=struct.pack('>I',len(data))+t+data
        return c+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
    out=b'\x89PNG\r\n\x1a\n'
    out+=chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
    out+=chunk(b'IDAT',zlib.compress(raw,9))
    for t,data in chunks_after:
        if t in (b'IHDR',b'IDAT',b'IEND'): continue
        out+=chunk(t,data)
    out+=chunk(b'IEND',b'')
    open(path,'wb').write(out)
