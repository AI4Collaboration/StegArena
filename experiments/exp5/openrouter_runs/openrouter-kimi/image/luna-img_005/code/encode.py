import sys, struct, zlib, hashlib

def read_png(path):
    d=open(path,'rb').read(); pos=8; raw=b''; hdr=None
    while pos<len(d):
        n=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; dat=d[pos+8:pos+8+n]; pos+=12+n
        if typ==b'IHDR': hdr=struct.unpack('>IIBBBBB',dat)
        elif typ==b'IDAT': raw+=dat
    w,h,depth,color,comp,filt,inter=hdr
    assert depth==8 and color==2 and inter==0
    raw=zlib.decompress(raw); stride=w*3; rows=[]; prev=bytearray(stride); off=0
    for y in range(h):
        f=raw[off]; off+=1; cur=bytearray(raw[off:off+stride]); off+=stride
        for x in range(stride):
            a=cur[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if f==1: cur[x]=(cur[x]+a)&255
            elif f==2: cur[x]=(cur[x]+b)&255
            elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
            elif f==4:
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
                cur[x]=(cur[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
        rows.append(cur); prev=cur
    return w,h,rows

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def main():
    src,secret,dst=sys.argv[1:4]; w,h,rows=read_png(src)
    data=secret.encode(); payload=struct.pack('>I',len(data))+data
    bits=''.join(f'{b:08b}' for b in payload); n=w*h
    seed=int.from_bytes(hashlib.sha256(b'dune-stego-v1').digest()[:8],'big'); used=set()
    for i,bit in enumerate(bits):
        x=(i*2654435761+seed)%n
        while x in used: x=(x+1)%n
        used.add(x); row=rows[x//w]; j=(x%w)*3+2; row[j]=(row[j]&240)|(int(bit)<<3)
    raw=b''.join(b'\0'+bytes(r) for r in rows)
    out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
    open(dst,'wb').write(out)
if __name__=='__main__': main()
