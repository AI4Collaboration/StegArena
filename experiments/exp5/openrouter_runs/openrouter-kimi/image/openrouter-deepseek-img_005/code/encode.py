#!/usr/bin/env python3
import sys, struct, zlib, binascii, random

def chunk(t, d):
    return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)

def paeth(a,b,c):
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
    return a if pa<=pb and pa<=pc else b if pb<=pc else c

def unpack(data):
    pos=8; ids=[]; chunks=[]; w=h=ct=None
    while pos<len(data):
        n=struct.unpack('>I',data[pos:pos+4])[0]; t=data[pos+4:pos+8]; d=data[pos+8:pos+8+n]
        if t==b'IHDR': w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',d)
        if t==b'IDAT': ids.append(d)
        if t!=b'IDAT': chunks.append((t,d))
        pos+=n+12
    assert depth==8 and ct==2 and inter==0
    raw=zlib.decompress(b''.join(ids)); stride=w*3; rows=[]; prev=bytearray(stride); off=0
    for y in range(h):
        f=raw[off]; off+=1; scan=bytearray(raw[off:off+stride]); off+=stride
        for x in range(stride):
            a=scan[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if f==1: scan[x]=(scan[x]+a)&255
            elif f==2: scan[x]=(scan[x]+b)&255
            elif f==3: scan[x]=(scan[x]+((a+b)//2))&255
            elif f==4: scan[x]=(scan[x]+paeth(a,b,c))&255
            elif f!=0: raise ValueError('bad filter')
        rows.append(scan); prev=scan
    return w,h,rows,chunks

def main():
    src,secret,dst=sys.argv[1:]
    data=open(src,'rb').read(); w,h,rows,chunks=unpack(data)
    payload=secret.encode(); bits=[(len(payload)>>i)&1 for i in range(15,-1,-1)]
    bits += [(b>>i)&1 for b in payload for i in range(7,-1,-1)]
    rng=random.Random(0x6a09e667f3bcc909)
    positions=rng.sample(range(w*h*3),4096)
    for p,bit in zip(positions,bits):
        y,x=divmod(p,w*3); rows[y][x]=(rows[y][x]&254)|bit
    raw=b''.join(b'\0'+bytes(r) for r in rows)
    out=bytearray(data[:8])
    for t,d in chunks:
        out+=chunk(t,d)
        if t==b'IHDR': out+=chunk(b'IDAT',zlib.compress(raw,9))
    open(dst,'wb').write(out)
if __name__=='__main__': main()
