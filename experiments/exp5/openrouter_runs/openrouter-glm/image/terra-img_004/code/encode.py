import sys, zlib, struct

def read_png(path):
    d=open(path,'rb').read()
    i=8; idat=b''; ihdr=None
    while i<len(d):
        ln,typ=struct.unpack('>I4s',d[i:i+8])
        data=d[i+8:i+8+ln]
        if typ==b'IHDR': ihdr=data
        elif typ==b'IDAT': idat+=data
        i+=12+ln
    return ihdr, zlib.decompress(idat)

def write_png(path, ihdr, raw):
    def chunk(t,data):
        return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
    out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ihdr)
    comp=zlib.compress(raw,9)
    for j in range(0,len(comp),65536):
        out+=chunk(b'IDAT',comp[j:j+65536])
    out+=chunk(b'IEND',b'')
    open(path,'wb').write(out)

def main():
    inp,secret,outp=sys.argv[1],sys.argv[2],sys.argv[3]
    ihdr,raw=read_png(inp)
    w,h,bd,ct=struct.unpack('>IIBB',ihdr[:10])
    assert bd==8 and ct==2
    stride=w*3
    msg=secret.encode()
    bits=''.join(f'{b:08b}' for b in msg)
    # embed: 32-bit length then bits, in LSB of blue channel
    lbits=f'{len(msg):032b}'+bits
    raw=bytearray(raw)
    idx=0
    for row in range(h):
        base=row*stride
        for x in range(w):
            if idx>=len(lbits): break
            p=base+x*3+2
            raw[p]=(raw[p]&0xFE)|int(lbits[idx]); idx+=1
        if idx>=len(lbits): break
    write_png(outp,bytes(ihdr),bytes(raw))

main()
