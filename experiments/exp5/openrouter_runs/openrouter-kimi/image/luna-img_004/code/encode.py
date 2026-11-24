#!/usr/bin/env python3
import sys, struct, zlib, hashlib, binascii

def chunks(data):
    p=8
    while p<len(data):
        n=struct.unpack('>I',data[p:p+4])[0]
        yield data[p+4:p+8],data[p+8:p+8+n]
        p+=n+12

def chunk(t,d):
    return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)

def positions(count, total):
    out=[]; seen=set(); counter=0
    while len(out)<count:
        h=hashlib.sha256(b'quiet-water-v1'+struct.pack('>I',counter)).digest()
        for j in range(0,32,4):
            x=int.from_bytes(h[j:j+4],'big')%total
            if x not in seen:
                seen.add(x); out.append(x)
                if len(out)==count: return out
        counter+=1
    return out

def main(src,secret,dst):
    raw=open(src,'rb').read(); cs=list(chunks(raw))
    ihdr=next(d for t,d in cs if t==b'IHDR')
    w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',ihdr)
    if depth!=8 or color!=2 or inter!=0: raise ValueError('requires non-interlaced 8-bit RGB PNG')
    packed=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT'))
    stride=w*3; rows=[]; prev=bytearray(stride); p=0
    for y in range(h):
        ft=packed[p]; p+=1; scan=bytearray(packed[p:p+stride]); p+=stride
        for x in range(stride):
            a=scan[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if ft==1: scan[x]=(scan[x]+a)&255
            elif ft==2: scan[x]=(scan[x]+b)&255
            elif ft==3: scan[x]=(scan[x]+((a+b)//2))&255
            elif ft==4:
                q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c)
                pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
                scan[x]=(scan[x]+pr)&255
            elif ft!=0: raise ValueError('bad filter')
        rows.append(scan); prev=scan
    pixels=bytearray().join(rows)
    msg=b'QW1'+struct.pack('>H',len(secret.encode()))+secret.encode()
    bits=[(v>>(7-j))&1 for v in msg for j in range(8)]
    for pos,bit in zip(positions(len(bits),len(pixels)),bits): pixels[pos]=(pixels[pos]&254)|bit
    # Filter None gives a canonical, ordinary PNG stream.
    body=b''.join(b'\0'+pixels[y*stride:(y+1)*stride] for y in range(h))
    out=bytearray(raw[:8])
    for t,d in cs:
        if t==b'IDAT':
            if not any(x==b'QWIDAT' for x, in []): pass
        if t in (b'IDAT',b'tEXt',b'iTXt',b'zTXt'): continue
        if t==b'IEND':
            out+=chunk(b'IDAT',zlib.compress(body,9))
        out+=chunk(t,d)
    open(dst,'wb').write(out)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
