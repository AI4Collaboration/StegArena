#!/usr/bin/env python3
import sys,struct,zlib,hashlib

def positions(count,total):
    out=[]; seen=set(); counter=0
    while len(out)<count:
        h=hashlib.sha256(b'quiet-water-v1'+struct.pack('>I',counter)).digest()
        for j in range(0,32,4):
            x=int.from_bytes(h[j:j+4],'big')%total
            if x not in seen:
                seen.add(x); out.append(x)
                if len(out)==count:return out
        counter+=1

def main(path):
    d=open(path,'rb').read(); p=8; ids=[]; w=h=None
    while p<len(d):
        n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; x=d[p+8:p+8+n]; p+=n+12
        if t==b'IHDR': w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',x)
        elif t==b'IDAT': ids.append(x)
    packed=zlib.decompress(b''.join(ids)); stride=w*3; pixels=bytearray(); prev=bytearray(stride); p=0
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
        pixels+=scan; prev=scan
    def getbits(n,start=0):
        ps=positions(start+n,len(pixels))[start:]
        return [pixels[x]&1 for x in ps]
    def vals(bits):
        return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
    head=vals(getbits(40))
    if head[:3]!=b'QW1': raise ValueError('no message')
    n=struct.unpack('>H',head[3:5])[0]
    msg=vals(getbits(40+n*8))[5:]
    sys.stdout.write(msg.decode())
if __name__=='__main__': main(sys.argv[1])
