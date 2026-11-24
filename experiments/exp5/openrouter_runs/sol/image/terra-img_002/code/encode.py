import sys,struct,zlib,random,hashlib

def read_png(path):
    data=open(path,'rb').read(); pos=8; packed=b''
    while pos<len(data):
        n=struct.unpack('>I',data[pos:pos+4])[0]; t=data[pos+4:pos+8]; d=data[pos+8:pos+8+n];pos+=12+n
        if t==b'IHDR': header=d
        if t==b'IDAT': packed+=d
    w,h,depth,color,*_=struct.unpack('>IIBBBBB',header)
    assert depth==8 and color==2
    raw=zlib.decompress(packed); stride=w*3; out=bytearray(); prev=bytearray(stride)
    for y in range(h):
        f=raw[y*(stride+1)]; row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
        for x in range(stride):
            a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
            if f==1: v=a
            elif f==2: v=b
            elif f==3: v=(a+b)//2
            elif f==4:
                p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
            else:v=0
            row[x]=(row[x]+v)&255
        out.extend(row);prev=row
    return header,out

def positions(n,count):
    return random.Random(92751063).sample(range(n),count)

def mask(n):return hashlib.shake_256(b'landscape-pixel-stream-v2').digest(n)

def write_png(path,header,pixels):
    w,h,*_=struct.unpack('>IIBBBBB',header);stride=w*3
    rows=[]
    for y in range(h):
        row=pixels[y*stride:(y+1)*stride]
        filtered=bytes((v-(row[x-3] if x>=3 else 0))&255 for x,v in enumerate(row))
        rows.append(b'\x01'+filtered)
    raw=b''.join(rows)
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))

def main():
    header,pixels=read_png(sys.argv[1]); rng=random.Random(718275); pixels=bytearray((v&254)|rng.getrandbits(1) for v in pixels[:8192])+pixels[8192:];secret=sys.argv[2].encode();payload=struct.pack('>H',len(secret))+secret
    payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
    # Fixed-size position list keeps the extraction prefix stable.
    loc=positions(len(pixels),8192)
    for i in range(len(payload)*8):
        j=loc[i];pixels[j]=(pixels[j]&254)|((payload[i//8]>>(7-i%8))&1)
    write_png(sys.argv[3],header,pixels)
if __name__=='__main__':main()
