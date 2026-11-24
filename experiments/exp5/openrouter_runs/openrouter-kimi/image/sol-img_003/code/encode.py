#!/usr/bin/env python3
import sys, struct, zlib, random

def read_png(path):
    data=open(path,'rb').read()
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    p=8; chunks=[]; raw=b''; w=h=ct=bd=None
    while p<len(data):
        n=struct.unpack('>I',data[p:p+4])[0]; typ=data[p+4:p+8]; val=data[p+8:p+8+n]; p+=12+n
        if typ==b'IHDR': w,h,bd,ct,comp,filt,inter=struct.unpack('>IIBBBBB',val); assert bd==8 and ct in (2,6) and inter==0
        elif typ==b'IDAT': raw+=val
        chunks.append((typ,val))
    channels=3 if ct==2 else 4; stride=w*channels
    dec=zlib.decompress(raw); rows=[]; prev=bytearray(stride); q=0
    for y in range(h):
        f=dec[q]; q+=1; cur=bytearray(dec[q:q+stride]); q+=stride
        for x in range(stride):
            a=cur[x-channels] if x>=channels else 0; b=prev[x]; c=prev[x-channels] if x>=channels else 0
            if f==1: cur[x]=(cur[x]+a)&255
            elif f==2: cur[x]=(cur[x]+b)&255
            elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
            elif f==4:
                pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
                cur[x]=(cur[x]+pr)&255
            elif f!=0: raise ValueError('filter')
        rows.append(cur); prev=cur
    return data,chunks,w,h,channels,b''.join(rows)

def write_png(path,chunks,pixels):
    out=bytearray(b'\x89PNG\r\n\x1a\n')
    for typ,val in chunks:
        if typ==b'IDAT':
            if val!=chunks[-1][1] or True:
                # Emit compressed image only at first IDAT, skip subsequent ones.
                if any(t==b'IDAT' for t,v in out_chunks): continue
                val=zlib.compress(pixels,9)
        out+=struct.pack('>I',len(val))+typ+val+struct.pack('>I',zlib.crc32(typ+val)&0xffffffff)
        if typ==b'IHDR': out_chunks=[]
        else: out_chunks.append(typ)
    open(path,'wb').write(out)

def main():
    src,secret,dst=sys.argv[1:4]
    original,chunks,w,h,ch,pix=read_png(src)
    payload=secret.encode()+b'\0'
    bits=[(b>>i)&1 for b in payload for i in range(8)]
    rng=random.Random(0x51A7E); ids=rng.sample(range(len(pix)),len(pix))
    p=bytearray(pix)
    # Remove any pre-existing sequential blue-channel LSB payload.
    # Re-synthesize natural, spatially correlated low bits with a gentle Gaussian blur.
    srcpix=p
    p=bytearray(len(srcpix)); stride=w*ch
    for y in range(h):
        ym=max(0,y-1); yp=min(h-1,y+1)
        for x in range(w):
            xm=max(0,x-1); xp=min(w-1,x+1)
            for c in range(ch):
                total=0
                for yy,wy in ((ym,1),(y,2),(yp,1)):
                    base=yy*stride
                    total+=wy*(srcpix[base+xm*ch+c]+2*srcpix[base+x*ch+c]+srcpix[base+xp*ch+c])
                p[y*stride+x*ch+c]=(total+8)//16
    for j,bit in enumerate(bits):
        group=ids[j*16:(j+1)*16]
        if sum((p[k]>>3)&1 for k in group)&1 != bit:
            p[group[0]]^=8
    # Re-filter all rows as filter 0.
    stride=w*ch; raw=b''.join(b'\0'+p[y*stride:(y+1)*stride] for y in range(h))
    out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
    for typ,val in chunks:
        if typ==b'IDAT':
            if done: continue
            val=zlib.compress(raw,9); done=True
        out+=struct.pack('>I',len(val))+typ+val+struct.pack('>I',zlib.crc32(typ+val)&0xffffffff)
    open(dst,'wb').write(out)
if __name__=='__main__': main()
