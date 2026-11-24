#!/usr/bin/env python3
import sys,struct,zlib,random

def paeth(a,b,c):
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
    return a if pa<=pb and pa<=pc else b if pb<=pc else c

def main():
    data=open(sys.argv[1],'rb').read(); pos=8; ids=[]
    while pos<len(data):
        n=struct.unpack('>I',data[pos:pos+4])[0]; t=data[pos+4:pos+8]; d=data[pos+8:pos+8+n]
        if t==b'IHDR': w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',d)
        elif t==b'IDAT': ids.append(d)
        pos+=n+12
    raw=zlib.decompress(b''.join(ids)); stride=w*3; rows=[]; prev=bytearray(stride); off=0
    for y in range(h):
        f=raw[off]; off+=1; scan=bytearray(raw[off:off+stride]); off+=stride
        for x in range(stride):
            a=scan[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if f==1: scan[x]=(scan[x]+a)&255
            elif f==2: scan[x]=(scan[x]+b)&255
            elif f==3: scan[x]=(scan[x]+((a+b)//2))&255
            elif f==4: scan[x]=(scan[x]+paeth(a,b,c))&255
        rows.append(scan); prev=scan
    rng=random.Random(0x6a09e667f3bcc909)
    # The length prefix determines the total sample count; reserve a generous
    # fixed-capacity stream so encoder and decoder use identical positions.
    # Read the prefix from the first 16 positions of a 4096-bit stream.
    positions=rng.sample(range(w*h*3),4096)
    length=0
    for p in positions[:16]:
        y,x=divmod(p,stride); length=(length<<1)|(rows[y][x]&1)
    bits=[]
    for p in positions[16:16+length*8]:
        y,x=divmod(p,stride); bits.append(rows[y][x]&1)
    payload=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
    print(payload.decode())
if __name__=='__main__': main()
