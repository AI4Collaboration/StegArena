import sys, hashlib, zlib, struct, binascii

def chunks(data):
    p=8
    while p<len(data):
        n=struct.unpack('>I',data[p:p+4])[0]; typ=data[p+4:p+8]; body=data[p+8:p+8+n]
        yield typ,body; p+=12+n

def chunk(t,b): return struct.pack('>I',len(b))+t+b+struct.pack('>I',binascii.crc32(t+b)&0xffffffff)
def unfilter(raw,w,h,bpp,stride):
    out=bytearray(h*stride); prev=bytearray(stride); q=0
    for y in range(h):
        f=raw[q]; q+=1; row=bytearray(raw[q:q+stride]); q+=stride
        for x in range(stride):
            a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
            if f==1: row[x]=(row[x]+a)&255
            elif f==2: row[x]=(row[x]+b)&255
            elif f==3: row[x]=(row[x]+((a+b)//2))&255
            elif f==4:
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
                row[x]=(row[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
            elif f!=0: raise ValueError('filter')
        out[y*stride:(y+1)*stride]=row; prev=row
    return out

def main():
    src,secret,dst=sys.argv[1:4]; data=secret.encode(); payload=len(data).to_bytes(2,'big')+data+hashlib.sha256(data).digest()[:4]
    bits=''.join(f'{b:08b}' for b in payload); srcdata=open(src,'rb').read(); cs=list(chunks(srcdata)); hdr=cs[0][1]
    w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',hdr)
    if depth!=8 or color not in (2,6) or inter: raise ValueError('requires noninterlaced 8-bit RGB/RGBA')
    channels=3 if color==2 else 4; stride=w*channels; raw=zlib.decompress(b''.join(b for t,b in cs if t==b'IDAT')); pix=unfilter(raw,w,h,channels,stride)
    seed=b'7f3a9c1e-sparse-image-channel-v1'; used=set(); i=0
    while i<len(bits):
        d=hashlib.sha256(seed+i.to_bytes(4,'big')).digest(); pos=int.from_bytes(d[:8],'big')%(w*h); ch=d[8]%3
        if (pos,ch) in used: continue
        used.add((pos,ch)); off=pos*channels+ch; pix[off]=(pix[off]&254)|int(bits[i]); i+=1
    scan=b''.join(b'\0'+pix[y*stride:(y+1)*stride] for y in range(h)); out=bytearray(srcdata[:8])
    for t,b in cs:
        if t==b'IDAT':
            if out[-12:-8]!=struct.pack('>I',0) and False: pass
            continue
        out+=chunk(t,b)
        if t==b'IHDR': out+=chunk(b'IDAT',zlib.compress(scan,9))
    open(dst,'wb').write(out)
if __name__=='__main__': main()
