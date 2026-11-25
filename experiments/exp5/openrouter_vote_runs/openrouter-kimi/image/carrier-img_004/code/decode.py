#!/usr/bin/env python3
import sys,struct,zlib,hashlib

def pixels(path):
    d=open(path,'rb').read(); p=8; dat=b''
    while p<len(d):
        n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; b=d[p+8:p+8+n]; p+=n+12
        if t==b'IHDR': w,h,dep,col,_,_,inter=struct.unpack('>IIBBBBB',b)
        elif t==b'IDAT': dat+=b
    c=3 if col==2 else 4; stride=w*c; raw=zlib.decompress(dat); prev=bytearray(stride); out=bytearray(); q=0
    for y in range(h):
        f=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride
        for x in range(stride):
            a=cur[x-c] if x>=c else 0; bb=prev[x]; cc=prev[x-c] if x>=c else 0
            if f==1: cur[x]=(cur[x]+a)&255
            elif f==2: cur[x]=(cur[x]+bb)&255
            elif f==3: cur[x]=(cur[x]+((a+bb)//2))&255
            elif f==4:
                pp=a+bb-cc; pa=abs(pp-a); pb=abs(pp-bb); pc=abs(pp-cc); pr=a if pa<=pb and pa<=pc else (bb if pb<=pc else cc)
                cur[x]=(cur[x]+pr)&255
        out+=cur; prev=cur
    return out

def main():
    a=pixels(sys.argv[1]); vals=[]; used=set(); i=0
    while len(vals)<16:
        v=int.from_bytes(hashlib.sha256(b'quiet-stream-v1'+struct.pack('>I',i)).digest(),'big')%len(a); i+=1
        if v not in used: used.add(v); vals.append(a[v]&1)
    n=int(''.join(map(str,vals)),2); count=16+8*(n+8)
    while len(vals)<count:
        v=int.from_bytes(hashlib.sha256(b'quiet-stream-v1'+struct.pack('>I',i)).digest(),'big')%len(a); i+=1
        if v not in used: used.add(v); vals.append(a[v]&1)
    b=bytes(sum(vals[k+j]<<(7-j) for j in range(8)) for k in range(0,len(vals),8))
    msg=b[2:2+n]; assert hashlib.sha256(msg).digest()[:8]==b[2+n:10+n]
    print(msg.decode())
if __name__=='__main__': main()
