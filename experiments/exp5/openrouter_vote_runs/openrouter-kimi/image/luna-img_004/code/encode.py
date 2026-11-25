#!/usr/bin/env python3
import sys,struct,zlib,hashlib,random

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def main():
    raw=open(sys.argv[1],'rb').read(); secret=sys.argv[2].encode(); p=8; ids=[]; other=[]
    while p<len(raw):
        n=struct.unpack('>I',raw[p:p+4])[0]; t=raw[p+4:p+8]; d=raw[p+8:p+8+n]; p+=n+12
        if t==b'IHDR': ih=d
        elif t==b'IDAT': ids.append(d)
        elif t not in (b'tEXt',b'caBX',b'iTXt',b'zTXt'): other.append((t,d))
    w,h,depth,ctype,_,_,inter=struct.unpack('>IIBBBBB',ih)
    if depth!=8 or ctype not in (2,6) or inter: raise ValueError('RGB/RGBA only')
    bpp=3 if ctype==2 else 4; stride=w*bpp; dat=zlib.decompress(b''.join(ids)); rows=[]; prev=bytearray(stride); p=0
    for y in range(h):
        ft=dat[p]; p+=1; cur=bytearray(dat[p:p+stride]); p+=stride
        for x in range(stride):
            a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
            if ft==1: cur[x]=(cur[x]+a)&255
            elif ft==2: cur[x]=(cur[x]+b)&255
            elif ft==3: cur[x]=(cur[x]+((a+b)//2))&255
            elif ft==4:
                q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c); cur[x]=(cur[x]+pr)&255
        rows.append(cur); prev=cur
    payload=b'ST2'+struct.pack('>H',len(secret))+hashlib.sha256(secret).digest()[:8]+secret
    bits=[(v>>i)&1 for v in payload for i in range(7,-1,-1)]
    if len(bits)>h: raise ValueError('message too long')
    rng=random.Random(0x51A7); scan=bytearray()
    for y,row in enumerate(rows):
        bit=bits[y] if y<len(bits) else rng.randrange(2)
        ft=3 if bit==0 else 4; scan.append(ft)
        for x,v in enumerate(row):
            a=row[x-bpp] if x>=bpp else 0; b=rows[y-1][x] if y else 0; c=rows[y-1][x-bpp] if y and x>=bpp else 0
            if ft==0: pred=0
            elif ft==1: pred=a
            elif ft==2: pred=b
            elif ft==3: pred=(a+b)//2
            else:
                q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pred=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
            scan.append((v-pred)&255)
    out=bytearray(raw[:8]); done=False
    for t,d in [(b'IHDR',ih)]+other:
        if t==b'IEND' and not done: out.extend(chunk(b'IDAT',zlib.compress(scan,9))); done=True
        out.extend(chunk(t,d))
    if not done: out.extend(chunk(b'IDAT',zlib.compress(scan,9))); out.extend(chunk(b'IEND',b''))
    open(sys.argv[3],'wb').write(out)
if __name__=='__main__': main()
