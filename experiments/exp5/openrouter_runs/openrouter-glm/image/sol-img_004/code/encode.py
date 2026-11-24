import sys, zlib, struct
from PIL import Image

def paeth(a,b,c):
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
    if pa<=pb and pa<=pc: return a
    if pb<=pc: return b
    return c

inp,secret,outp=sys.argv[1],sys.argv[2],sys.argv[3]
im=Image.open(inp).convert('RGB')
w,h=im.size
px=im.load()

# --- clean LSB plane: set LSB of each channel to bit1 of left neighbor (natural correlation) ---
raw=[]
for y in range(h):
    row=bytearray()
    for x in range(w):
        r,g,b=px[x,y]
        # clean LSBs
        r&=0xFE; g&=0xFE; b&=0xFE
        if x>0:
            pr,pg,pb_=px[x-1,y]
            r|= (pr>>1)&1; g|=(pg>>1)&1; b|=(pb_>>1)&1
        else:
            r|= (r>>1)&1; g|=(g>>1)&1; b|=(b>>1)&1
        row+=bytes((r,g,b))
    raw.append(bytes(row))

# --- message bits -> filter types ---
msg=secret.encode()
bits=[1,1,1,1,1,1,1,1]  # start marker (8 ones)
for byte in msg:
    for i in range(8):
        bits.append((byte>>i)&1)
bits+=[0,0,0,0,0,0,0,0]
assert len(bits)<=h, "not enough rows"

stride=w*3
out=bytearray()
idat=bytearray()
for y in range(h):
    line=raw[y]
    if y<len(bits):
        ftype=1 if bits[y]==1 else 0
    else:
        ftype=0
    if ftype==0:
        filt=line
    else: # Up
        prev=raw[y-1] if y>0 else bytes(stride)
        filt=bytes((line[i]-prev[i])&0xFF for i in range(stride))
    idat+=bytes([ftype])+filt

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)

png=b'\x89PNG\r\n\x1a\n'
png+=chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
png+=chunk(b'IDAT',zlib.compress(bytes(idat),9))
png+=chunk(b'IEND',b'')
open(outp,'wb').write(png)
print("encoded",len(msg),"bytes in",len(bits),"rows; size",len(png))
