import sys,struct,zlib,random,hashlib

def read(path):
    raw=open(path,'rb').read(); pos=8; chunks=[]; packed=b''
    while pos<len(raw):
        n=struct.unpack('>I',raw[pos:pos+4])[0]; t=raw[pos+4:pos+8]; d=raw[pos+8:pos+8+n]; pos+=12+n
        chunks.append((t,d))
        if t==b'IHDR': w,h,depth,col,_,_,inter=struct.unpack('>IIBBBBB',d)
        if t==b'IDAT': packed+=d
    assert depth==8 and col==2 and inter==0
    data=zlib.decompress(packed); stride=w*3; rows=[]; prev=bytearray(stride); off=0
    for y in range(h):
        f=data[off]; off+=1; row=bytearray(data[off:off+stride]); off+=stride
        for i in range(stride):
            a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
            if f==1: v=a
            elif f==2: v=b
            elif f==3: v=(a+b)//2
            elif f==4:
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
            else: v=0
            row[i]=(row[i]+v)&255
        rows.append(row); prev=row
    return w,h,chunks,bytearray().join(rows)

def locations(n,k):
    return [n-3*(i+1) for i in range(k)]
def mask(n): return hashlib.shake_256(b'landscape-pixel-stream-v1').digest(n)
def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def main():
    src,secret,dst=sys.argv[1:]; w,h,chunks,pix=read(src)
    msg=secret.encode(); payload=struct.pack('>H',len(msg))+msg; payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
    for j,idx in enumerate(locations(len(pix),len(payload)*8)):
        pix[idx]=(pix[idx]&254)|((payload[j//8]>>(7-j%8))&1)
    # Retain the source scanline predictors.
    raw=open(src,'rb').read(); pos=8; packed=b''
    while pos<len(raw):
        size=int.from_bytes(raw[pos:pos+4],'big'); typ=raw[pos+4:pos+8]
        if typ==b'IDAT': packed+=raw[pos+8:pos+8+size]
        pos+=12+size
    original=zlib.decompress(packed); rows=[]; stride=w*3; prev=bytearray(stride)
    for y in range(h):
        row=pix[y*stride:(y+1)*stride]; f=original[y*(stride+1)]; filtered=bytearray(stride)
        for i,v in enumerate(row):
            a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
            if f==1: pred=a
            elif f==2: pred=b
            elif f==3: pred=(a+b)//2
            elif f==4:
                q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
            else: pred=0
            filtered[i]=(v-pred)&255
        rows.append(bytes([f])+filtered); prev=row
    compressed=zlib.compress(b''.join(rows),6); out=b'\x89PNG\r\n\x1a\n'; added=False
    for typ,d in chunks:
        if typ==b'IDAT':
            if not added:
                for offset in range(0,len(compressed),len(compressed)): out+=chunk(b'IDAT',compressed[offset:offset+len(compressed)])
                added=True
        else: out+=chunk(typ,d)
    open(dst,'wb').write(out)
if __name__=='__main__': main()
