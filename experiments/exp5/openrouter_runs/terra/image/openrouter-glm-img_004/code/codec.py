import struct,zlib,random

def chunks(data):
    pos=8
    while pos<len(data):
        n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; d=data[pos+8:pos+8+n]; yield typ,d; pos+=12+n
        if typ==b'IEND': break

def paeth(a,b,c):
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
    return a if pa<=pb and pa<=pc else b if pb<=pc else c

def read(path):
    data=open(path,'rb').read(); cs=list(chunks(data)); w,h,depth,col,comp,filt,inter=struct.unpack('>IIBBBBB',cs[0][1]); assert (depth,col,inter)==(8,2,0)
    raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); stride=w*3; pixels=bytearray(); filters=[]; prev=bytearray(stride); pos=0
    for y in range(h):
        f=raw[pos]; pos+=1; filters.append(f); row=bytearray(raw[pos:pos+stride]); pos+=stride
        for x in range(stride):
            a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            row[x]=(row[x]+(0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)))&255
        pixels.extend(row); prev=row
    return cs,w,h,pixels,filters

def save(path,cs,w,h,pix,filters):
    stride=w*3; raw=bytearray(); prev=bytearray(stride)
    for y in range(h):
        row=pix[y*stride:(y+1)*stride]; f=filters[y]; raw.append(f)
        for x,v in enumerate(row):
            a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            raw.append((v-(0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)))&255)
        prev=row
    out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
    for t,d in cs:
        if t==b'IDAT':
            if done: continue
            d=zlib.compress(raw,9); done=True
        out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(path,'wb').write(out)

def indexes(n,k): return random.Random(57182736).sample(range(n),k)
