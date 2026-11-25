#!/usr/bin/env python3
import sys, struct, zlib, random

def chunks(b):
    p=8
    while p<len(b):
        n=struct.unpack('>I',b[p:p+4])[0]
        yield b[p+4:p+8],b[p+8:p+8+n]
        p+=n+12

def chunk(t,d):
    return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)

src,secret,dst=sys.argv[1:4]
b=open(src,'rb').read(); cs=list(chunks(b)); ih=cs[0][1]
w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
assert depth==8 and color==2 and inter==0
raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT'))
stride=w*3; rows=[]; prev=bytearray(stride); p=0
for y in range(h):
    ft=raw[p]; p+=1; scan=bytearray(raw[p:p+stride]); p+=stride
    for x in range(stride):
        a=scan[x-3] if x>=3 else 0; bb=prev[x]; c=prev[x-3] if x>=3 else 0
        if ft==1: scan[x]=(scan[x]+a)&255
        elif ft==2: scan[x]=(scan[x]+bb)&255
        elif ft==3: scan[x]=(scan[x]+((a+bb)//2))&255
        elif ft==4:
            q=a+bb-c; pa=abs(q-a); pb=abs(q-bb); pc=abs(q-c)
            scan[x]=(scan[x]+(a if pa<=pb and pa<=pc else bb if pb<=pc else c))&255
    rows.append(scan); prev=scan
pixels=bytearray().join(rows)
msg=secret.encode(); bits=''.join(f'{x:08b}' for x in struct.pack('>I',len(msg))+msg)
rng=random.Random(0x51A7E); positions=rng.sample(range(len(pixels)),4096)[:len(bits)]
for pos,bit in zip(positions,bits):
    if (pixels[pos]&1)!=int(bit): pixels[pos] = pixels[pos]+1 if pixels[pos]<255 else pixels[pos]-1
out=bytearray(); p=0
for y in range(h):
    out.append(0); out+=pixels[p:p+stride]; p+=stride
result=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ih)+chunk(b'IDAT',zlib.compress(bytes(out),9))+chunk(b'IEND',b'')
open(dst,'wb').write(result)
