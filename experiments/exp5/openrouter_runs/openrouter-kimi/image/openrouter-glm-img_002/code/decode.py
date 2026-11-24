#!/usr/bin/env python3
import sys,struct,zlib,hashlib

def positions(count,total):
    out=set(); c=0
    while len(out)<count:
        h=hashlib.sha256(b'fjord-image-v1'+struct.pack('>I',c)).digest()
        for j in range(0,32,4):
            out.add(int.from_bytes(h[j:j+4],'big')%total)
            if len(out)==count:return sorted(out)
        c+=1

def main(path):
    data=open(path,'rb').read(); i=8; ids=[]; w=h=None
    while i<len(data):
        n=struct.unpack('>I',data[i:i+4])[0]; t=data[i+4:i+8]; d=data[i+8:i+8+n]; i+=n+12
        if t==b'IHDR': w,h,depth,ctype,_,_,inter=struct.unpack('>IIBBBBB',d)
        elif t==b'IDAT': ids.append(d)
    packed=zlib.decompress(b''.join(ids)); stride=w*3; rows=[]; prev=bytearray(stride); p=0
    for y in range(h):
        ft=packed[p]; p+=1; scan=bytearray(packed[p:p+stride]); p+=stride
        for x in range(stride):
            a=scan[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if ft==1:scan[x]=(scan[x]+a)&255
            elif ft==2:scan[x]=(scan[x]+b)&255
            elif ft==3:scan[x]=(scan[x]+((a+b)//2))&255
            elif ft==4:
                q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c)
                scan[x]=(scan[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
        rows.append(scan);prev=scan
    def getbits(n,skip=0):
        loc=positions(skip+n,w*h*3)[skip:]
        return [rows[pos//stride][pos%stride]&1 for pos in loc]
    def vals(bits):return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
    head=vals(getbits(40))
    if head[:3]!=b'FJ1':raise ValueError('no payload')
    n=struct.unpack('>H',head[3:])[0]
    print(vals(getbits(40+n*8))[5:].decode())
if __name__=='__main__':main(sys.argv[1])
