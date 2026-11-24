import sys,struct,zlib
from encode_pixels import pixels

def chunks(data):
    p=8
    while p<len(data):
        n=struct.unpack('>I',data[p:p+4])[0]
        yield data[p+4:p+8],data[p+8:p+8+n]
        p+=12+n

def chunk(k,v): return struct.pack('>I',len(v))+k+v+struct.pack('>I',zlib.crc32(k+v)&0xffffffff)
def main(inp,secret,out):
    data=open(inp,'rb').read(); cs=list(chunks(data)); ih=next(v for k,v in cs if k==b'IHDR')
    w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',ih); bpp=3 if ct==2 else 4
    raw=zlib.decompress(b''.join(v for k,v in cs if k==b'IDAT'))
    pal=bytes(v for i in range(256) for v in ((i>>5)*36,((i>>2)&7)*36,(i&3)*85))
    scan=bytearray()
    for row in pixels(raw,w,h,bpp):
        scan.append(0)
        for x in range(w):
            r,g,b=row[x*bpp:x*bpp+3]; scan.append(((r//36)<<5)|((g//36)<<2)|(b//85))
    ih=struct.pack('>IIBBBBB',w,h,8,3,0,0,0); stream=zlib.compress(scan,9)
    msg=secret.encode(); packet=b'IDAT'+bytes([len(msg)])+msg
    # PNG permits arbitrary IDAT segmentation. Lengths above 1024 carry bytes.
    result=data[:8]+chunk(b'IHDR',ih)+chunk(b'PLTE',pal); p=0
    for b in packet:
        n=1024+b; result+=chunk(b'IDAT',stream[p:p+n]); p+=n
    result+=chunk(b'IDAT',stream[p:])+chunk(b'IEND',b'')
    open(out,'wb').write(result)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
