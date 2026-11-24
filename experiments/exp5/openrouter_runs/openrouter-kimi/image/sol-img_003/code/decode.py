#!/usr/bin/env python3
import sys,struct,zlib,random

def pixels(path):
    d=open(path,'rb').read(); p=8; dat=b''
    while p<len(d):
        n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; p+=n+12
        if t==b'IHDR': w,h,bd,ct,_,_,inter=struct.unpack('>IIBBBBB',v)
        elif t==b'IDAT': dat+=v
    ch=3 if ct==2 else 4; stride=w*ch; d=zlib.decompress(dat); prev=bytearray(stride); out=bytearray(); q=0
    for y in range(h):
        f=d[q]; q+=1; cur=bytearray(d[q:q+stride]); q+=stride
        for x in range(stride):
            a=cur[x-ch] if x>=ch else 0; b=prev[x]; c=prev[x-ch] if x>=ch else 0
            if f==1: cur[x]=(cur[x]+a)&255
            elif f==2: cur[x]=(cur[x]+b)&255
            elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
            elif f==4:
                pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
                cur[x]=(cur[x]+pr)&255
        out+=cur; prev=cur
    return out
p=pixels(sys.argv[1]); rng=random.Random(0x51A7E); result=bytearray(); byte=0
# Generate enough positions incrementally; stop at NUL.
ids=rng.sample(range(len(p)),len(p))
for j,k in enumerate(range(0,len(ids),16)):
    bit=sum((p[x]>>3)&1 for x in ids[k:k+16])&1
    byte|=bit<<(j%8)
    if j%8==7:
        if byte==0: break
        result.append(byte); byte=0
print(result.decode())
