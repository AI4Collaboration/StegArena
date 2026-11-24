#!/usr/bin/env python3
import sys, struct, zlib, hashlib

def read_png(path):
    data=open(path,'rb').read()
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    p=8; chunks=[]; raw=b''
    while p<len(data):
        n=struct.unpack('>I',data[p:p+4])[0]; typ=data[p+4:p+8]; val=data[p+8:p+8+n]; p+=12+n
        if typ==b'IHDR': w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',val)
        elif typ==b'IDAT': raw+=val
        elif typ not in (b'IEND',): chunks.append((typ,val))
    assert depth==8 and color in (2,6) and inter==0
    bpp=3 if color==2 else 4; stride=w*bpp
    src=zlib.decompress(raw); rows=[]; prev=bytearray(stride); q=0
    for y in range(h):
        ft=src[q]; q+=1; row=bytearray(src[q:q+stride]); q+=stride
        for x in range(stride):
            a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
            if ft==1: row[x]=(row[x]+a)&255
            elif ft==2: row[x]=(row[x]+b)&255
            elif ft==3: row[x]=(row[x]+((a+b)//2))&255
            elif ft==4:
                pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c)
                pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
                row[x]=(row[x]+pr)&255
            elif ft!=0: raise ValueError('filter')
        rows.append(row); prev=row
    return w,h,bpp,rows

def main(inp,secret,out):
    w,h,bpp,rows=read_png(inp)
    payload=b'ST1'+len(secret.encode()).to_bytes(2,'big')+secret.encode()
    bits=[(v>>(7-i))&1 for v in payload for i in range(8)]
    n=w*h*bpp
    assert len(bits)<n
    # A keyed, non-repeating permutation spreads the tiny payload over the image.
    order=list(range(n)); seed=b'quiet-image-v1'
    for i in range(n-1,0,-1):
        seed=hashlib.sha256(seed).digest()
        j=int.from_bytes(seed,'big')%(i+1)
        order[i],order[j]=order[j],order[i]
    for bit,pos in zip(bits,order):
        y=pos//(w*bpp); x=pos%(w*bpp)
        rows[y][x]=(rows[y][x]&254)|bit
    raw=b''.join(b'\0'+bytes(r) for r in rows)
    def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if bpp==3 else 6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
    open(out,'wb').write(png)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
