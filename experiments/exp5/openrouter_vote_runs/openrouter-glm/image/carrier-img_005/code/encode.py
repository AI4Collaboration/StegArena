import sys, zlib, struct

def read_png(path):
    d=open(path,'rb').read(); pos=8; idat=b''
    while pos<len(d):
        ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; data=d[pos+8:pos+8+ln]; pos+=12+ln
        if typ==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',data)
        elif typ==b'IDAT': idat+=data
    return w,h,bd,ct,idat

def unfilter(raw,w,h,nc):
    stride=w*nc; out=bytearray(); prev=bytearray(stride)
    pos=0
    for y in range(h):
        f=raw[pos]; pos+=1; line=bytearray(raw[pos:pos+stride]); pos+=stride
        if f==1:
            for i in range(nc,stride): line[i]=(line[i]+line[i-nc])&255
        elif f==2:
            for i in range(stride): line[i]=(line[i]+prev[i])&255
        elif f==3:
            for i in range(stride):
                a=line[i-nc] if i>=nc else 0
                line[i]=(line[i]+((a+prev[i])>>1))&255
        elif f==4:
            for i in range(stride):
                a=line[i-nc] if i>=nc else 0
                b=prev[i]; c=prev[i-nc] if i>=nc else 0
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
                pr=a if (pa<=pb and pa<=pc) else (b if pb<=pc else c)
                line[i]=(line[i]+pr)&255
        out+=line; prev=line
    return bytes(out)

def filter_scanlines(px,w,h,nc):
    # use filter type 0 for simplicity
    out=bytearray()
    for y in range(h):
        out.append(0); out+=px[y*stride:(y+1)*stride]
    return bytes(out)

inp,secret,outp=sys.argv[1],sys.argv[2],sys.argv[3]
w,h,bd,ct,idat=read_png(inp)
nc={0:1,2:3,3:1,4:2,6:4}[ct]
px=bytearray(unfilter(zlib.decompress(idat),w,h,nc))
stride=w*nc
msg=secret.encode()
bits=''.join(f'{b:08b}' for b in msg)
# embed in LSB of blue channel (or last channel) of pixels, starting at a pseudo-random offset
import random
random.seed(1337)
positions=list(range(0,w*h))
random.shuffle(positions)
for i,bit in enumerate(bits):
    p=positions[i]; off=p*nc+(nc-1)
    px[off]=(px[off]&0xFE)|(int(bit))
def chunk(t,data):
    c=t+data
    return struct.pack('>I',len(data))+c+struct.pack('>I',zlib.crc32(c)&0xffffffff)
raw=bytearray()
for y in range(h):
    raw.append(0); raw+=px[y*stride:(y+1)*stride]
out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,bd,ct,0,0,0))+chunk(b'IDAT',zlib.compress(bytes(raw),9))+chunk(b'IEND',b'')
open(outp,'wb').write(out)
