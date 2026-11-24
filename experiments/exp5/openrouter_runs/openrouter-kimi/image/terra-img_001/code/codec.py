import struct,zlib,random,hashlib
SEED=b'quiet-petals-7f39a2'
def readpng(path):
    b=open(path,'rb').read(); assert b[:8]==b'\x89PNG\r\n\x1a\n'
    p=8; dat=b''; w=h=ct=bd=None
    while p<len(b):
        n=struct.unpack('>I',b[p:p+4])[0]; typ=b[p+4:p+8]; d=b[p+8:p+8+n]; p+=12+n
        if typ==b'IHDR': w,h,bd,ct,_,_,inter=struct.unpack('>IIBBBBB',d); assert bd==8 and inter==0
        elif typ==b'IDAT': dat+=d
        elif typ==b'IEND': break
    channels={0:1,2:3,4:2,6:4}[ct]; stride=w*channels; raw=zlib.decompress(dat); rows=[]; prev=bytearray(stride); q=0
    for y in range(h):
        f=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride
        for x in range(stride):
            a=cur[x-channels] if x>=channels else 0; bb=prev[x]; c=prev[x-channels] if x>=channels else 0
            if f==1: cur[x]=(cur[x]+a)&255
            elif f==2: cur[x]=(cur[x]+bb)&255
            elif f==3: cur[x]=(cur[x]+((a+bb)//2))&255
            elif f==4:
                pp=a+bb-c; pa=abs(pp-a); pb=abs(pp-bb); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (bb if pb<=pc else c)
                cur[x]=(cur[x]+pr)&255
            elif f!=0: raise ValueError('filter')
        rows.append(cur); prev=cur
    return w,h,ct,channels,b''.join(rows)
def writepng(path,w,h,ct,pixels):
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    raw=b''.join(b'\0'+pixels[y*len(pixels)//h:(y+1)*len(pixels)//h] for y in range(h))
    out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
    open(path,'wb').write(out)
def stream(n):
    out=b''; i=0
    while len(out)<n: out+=hashlib.sha256(SEED+b'key'+i.to_bytes(4,'big')).digest(); i+=1
    return out[:n]
def positions(n,total): return random.Random(int.from_bytes(hashlib.sha256(SEED+b'pos').digest(),'big')).sample(range(total),n)
