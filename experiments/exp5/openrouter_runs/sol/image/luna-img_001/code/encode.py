import sys,struct,zlib,random

def load(path):
    src=open(path,'rb').read(); pos=8; data=b''
    while pos<len(src):
        n=struct.unpack('>I',src[pos:pos+4])[0]; t=src[pos+4:pos+8]; d=src[pos+8:pos+8+n]; pos+=n+12
        if t==b'IHDR': header=d
        if t==b'IDAT': data+=d
    w,h,depth,color,*_=struct.unpack('>IIBBBBB',header); assert depth==8 and color==2
    raw=zlib.decompress(data); stride=w*3; out=bytearray(); prev=bytearray(stride); at=0
    for y in range(h):
        f=raw[at]; at+=1; row=bytearray(raw[at:at+stride]); at+=stride
        for x in range(stride):
            a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if f==1: v=a
            elif f==2: v=b
            elif f==3: v=(a+b)//2
            elif f==4:
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
            else: v=0
            row[x]=(row[x]+v)&255
        out.extend(row); prev=row
    return header,out,w,h

def positions(n):
    return random.Random(819327).sample(range(n),8192)

def chunk(t,d):
    return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)

def save(path,header,pixels,w,h):
    stride=w*3; rows=[]; prev=bytes(stride)
    for y in range(h):
        row=pixels[y*stride:(y+1)*stride]
        rows.append(b'\x02'+bytes((a-b)&255 for a,b in zip(row,prev))); prev=row
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(b''.join(rows),6))+chunk(b'IEND',b''))

if __name__=='__main__':
    header,p,w,h=load(sys.argv[1])
    nw,nh=w//2,h//2
    q=bytearray()
    for y in range(nh):
        for x in range(nw):
            for c in range(3):
                k=(2*y*w+2*x)*3+c
                q.append((p[k]+p[k+3]+p[k+w*3]+p[k+w*3+3]+2)//4)
    p=q; w,h=nw,nh; header=struct.pack('>IIBBBBB',w,h,8,2,0,0,0)
    s=sys.argv[2].encode(); payload=struct.pack('>H',len(s))+s
    bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
    for ix,bit in zip(positions(len(p)),bits): p[ix]=(p[ix]&254)|bit
    save(sys.argv[3],header,p,w,h)
