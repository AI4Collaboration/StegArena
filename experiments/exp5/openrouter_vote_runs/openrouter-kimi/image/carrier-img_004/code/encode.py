#!/usr/bin/env python3
import sys, struct, zlib, hashlib

def read_png(path):
    data=open(path,'rb').read()
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    p=8; chunks=[]; raw=b''
    while p<len(data):
        n=struct.unpack('>I',data[p:p+4])[0]; typ=data[p+4:p+8]; body=data[p+8:p+8+n]; p+=12+n
        if typ==b'IHDR': w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',body); assert depth==8 and color in (2,6) and inter==0
        elif typ==b'IDAT': raw+=body
        elif typ not in (b'IEND',): chunks.append((typ,body))
    channels=3 if color==2 else 4; stride=w*channels
    dec=zlib.decompress(raw); rows=[]; filters=[]; prev=bytearray(stride); q=0
    for y in range(h):
        ft=dec[q]; filters.append(ft); q+=1; cur=bytearray(dec[q:q+stride]); q+=stride
        for x in range(stride):
            a=cur[x-channels] if x>=channels else 0; b=prev[x]; c=prev[x-channels] if x>=channels else 0
            if ft==1: cur[x]=(cur[x]+a)&255
            elif ft==2: cur[x]=(cur[x]+b)&255
            elif ft==3: cur[x]=(cur[x]+((a+b)//2))&255
            elif ft==4:
                pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
                cur[x]=(cur[x]+pr)&255
            elif ft!=0: raise ValueError('filter')
        rows.append(cur); prev=cur
    return w,h,channels,chunks,rows,filters

def positions(count,total):
    out=[]; used=set(); i=0
    while len(out)<count:
        v=int.from_bytes(hashlib.sha256(b'quiet-stream-v1'+struct.pack('>I',i)).digest(),'big')%total; i+=1
        if v not in used: used.add(v); out.append(v)
    return out

def main():
    src,secret,dst=sys.argv[1:4]; payload=secret.encode(); assert len(payload)<65536
    bits_data=struct.pack('>H',len(payload))+payload+hashlib.sha256(payload).digest()[:8]
    bits=[(b>>(7-j))&1 for b in bits_data for j in range(8)]
    w,h,c,chunks,rows,filters=read_png(src); flat=bytearray().join(rows)
    for pos,bit in zip(positions(len(bits),len(flat)),bits):
        if (flat[pos]&1)!=bit:
            if flat[pos]==0: flat[pos]=1
            elif flat[pos]==255: flat[pos]=254
            else:
                direction=hashlib.sha256(b'direction'+struct.pack('>I',pos)).digest()[0]&1
                flat[pos]=(flat[pos]+(1 if direction else -1))&255
    stride=w*c
    scan=bytearray()
    for y in range(h):
        ft=filters[y]; scan.append(ft); row=flat[y*stride:(y+1)*stride]; prev=flat[(y-1)*stride:y*stride] if y else bytes(stride)
        for x,v in enumerate(row):
            a=row[x-c] if x>=c else 0; b=prev[x]; cc=prev[x-c] if x>=c else 0
            if ft==0: pred=0
            elif ft==1: pred=a
            elif ft==2: pred=b
            elif ft==3: pred=(a+b)//2
            else:
                pp=a+b-cc; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-cc); pred=a if pa<=pb and pa<=pc else (b if pb<=pc else cc)
            scan.append((v-pred)&255)
    scan=bytes(scan)
    def chunk(t,b): return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
    ihdr=struct.pack('>IIBBBBB',w,h,8,2 if c==3 else 6,0,0,0)
    out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ihdr)
    # Retain only harmless standard metadata, before the image data.
    for t,b in chunks:
        if t in (b'gAMA',b'sRGB',b'pHYs'): out+=chunk(t,b)
    out+=chunk(b'IDAT',zlib.compress(scan,9))+chunk(b'IEND',b'')
    open(dst,'wb').write(out)
if __name__=='__main__': main()
