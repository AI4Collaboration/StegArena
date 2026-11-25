import sys,struct,zlib,binascii

def chunks(data):
    i=8
    while i<len(data):
        n=struct.unpack('>I',data[i:i+4])[0]
        yield data[i+4:i+8],data[i+8:i+8+n]
        i+=n+12

def chunk(t,d):
    return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)

def main(src,secret,dst):
    data=open(src,'rb').read(); cs=list(chunks(data)); ih=cs[0][1]
    w,h,depth,ct,_,_,_=struct.unpack('>IIBBBBB',ih)
    assert depth==8 and ct==2
    raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT'))
    stride=w*3; rows=[]; prev=bytearray(stride); pos=0
    for y in range(h):
        f=raw[pos]; pos+=1; scan=bytearray(raw[pos:pos+stride]); pos+=stride
        out=bytearray(stride)
        for x,v in enumerate(scan):
            a=out[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if f==0: q=0
            elif f==1: q=a
            elif f==2: q=b
            elif f==3: q=(a+b)//2
            elif f==4:
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
                q=a if pa<=pb and pa<=pc else b if pb<=pc else c
            else: raise ValueError(f)
            out[x]=(v+q)&255
        rows.append((f,out)); prev=out
    payload=bytes(v ^ 0xa5 for v in secret.encode())+b'\0'
    bits=[(v>>i)&1 for v in payload for i in range(7,-1,-1)]
    state=0x12345678
    for _ in range(100000):
        state ^= (state << 13) & 0xffffffff; state ^= state >> 17; state ^= (state << 5) & 0xffffffff
        bits.append(state & 1)
    assert len(bits)<=w*h*3
    k=0
    for f,row in rows:
        for x in range(stride):
            if k<len(bits): row[x]=(row[x]&254)|bits[k]; k+=1
            elif k < len(bits)+100000:
                row[x]=(row[x]&254)|((row[x]>>1)&1); k+=1
    out=bytearray()
    for f,row in rows:
        out.append(f)
        for x,v in enumerate(row):
            a=row[x-3] if x>=3 else 0
            # Reconstructing with the original filter requires original neighbors;
            # use filter 0 for all rows to avoid ambiguity.
        out.extend(row)
    # All output rows use filter 0.
    out=bytearray()
    for f,row in rows: out.append(0); out.extend(row)
    result=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ih)+chunk(b'IDAT',zlib.compress(bytes(out),9))+chunk(b'IEND',b'')
    open(dst,'wb').write(result)
if __name__=='__main__': main(*sys.argv[1:])
