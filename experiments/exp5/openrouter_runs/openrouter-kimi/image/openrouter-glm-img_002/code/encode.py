#!/usr/bin/env python3
import sys, struct, zlib, hashlib

def chunks(data):
    i=8
    while i<len(data):
        n=struct.unpack('>I',data[i:i+4])[0]
        yield data[i+4:i+8],data[i+8:i+8+n]
        i+=n+12

def positions(count, total):
    out=set(); c=0
    while len(out)<count:
        h=hashlib.sha256(b'fjord-image-v1'+struct.pack('>I',c)).digest()
        for j in range(0,32,4):
            out.add(int.from_bytes(h[j:j+4],'big')%total)
            if len(out)==count: return sorted(out)
        c+=1

def main(src, secret, dst):
    raw=open(src,'rb').read(); cs=list(chunks(raw)); ih=cs[0][1]
    w,h,depth,ctype,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
    if depth!=8 or ctype!=2 or inter!=0: raise ValueError('requires non-interlaced 8-bit RGB PNG')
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
                scan[x]=(scan[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
            elif ft!=0: raise ValueError('bad filter')
        rows.append(scan); prev=scan
    payload=b'FJ1'+struct.pack('>H',len(secret.encode()))+secret.encode()
    bits=[(v>>(7-k))&1 for v in payload for k in range(8)]
    loc=positions(len(bits),w*h*3)
    for pos,bit in zip(loc,bits):
        y,pos=divmod(pos,stride); x=pos
        rows[y][x]=(rows[y][x]&254)|bit
    # Store all scanlines with filter 0; lossless pixel values are unchanged except payload bits.
    stream=b''.join(b'\0'+bytes(r) for r in rows)
    compressed=zlib.compress(stream,9)
    out=bytearray(raw[:8])
    for t,d in cs:
        if t==b'IDAT':
            if out[-12:-8]!=struct.pack('>I',len(compressed)) or True:
                pass
            # Emit compressed image only at first IDAT.
            if any(t2==b'IDAT' for t2,_ in cs[:cs.index((t,d))]): continue
            d=compressed
        out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(dst,'wb').write(out)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
