import sys,struct,zlib,random

def load(path):
    p=open(path,'rb').read();pos=8;data=b''
    while pos<len(p):
        n=struct.unpack('>I',p[pos:pos+4])[0];t=p[pos+4:pos+8];v=p[pos+8:pos+8+n];pos+=12+n
        if t==b'IHDR': hdr=v
        if t==b'IDAT': data+=v
    w,h,depth,color,*_=struct.unpack('>IIBBBBB',hdr)
    assert depth==8 and color==2
    src=zlib.decompress(data);stride=w*3;out=bytearray();prev=bytearray(stride);q=0
    for y in range(h):
        f=src[q];q+=1;r=bytearray(src[q:q+stride]);q+=stride
        for x in range(stride):
            a=r[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
            if f==1: v=a
            elif f==2:v=b
            elif f==3:v=(a+b)//2
            elif f==4:
                p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
            else:v=0
            r[x]=(r[x]+v)&255
        out.extend(r);prev=r
    return hdr,w,h,out

def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def positions(n,k):return random.Random(10978231).sample(range(n),k)
def save(path,hdr,w,h,p):
    from PIL import Image
    Image.frombytes('RGB',(w,h),bytes(p)).save(path)
if __name__=='__main__':
    from PIL import Image
    import io
    im=Image.open(sys.argv[1]).convert('RGB').resize((1280,720));buf=io.BytesIO();im.save(buf,format='JPEG',quality=85);buf.seek(0);im=Image.open(sys.argv[1]).convert('RGB').resize((512,288))
    w,h=im.size;hdr=struct.pack('>IIBBBBB',w,h,8,2,0,0,0);p=bytearray(im.tobytes());s=sys.argv[2].encode();payload=len(s).to_bytes(2,'big')+s
    bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
    for idx,bit in zip(positions(len(p),len(bits)),bits):p[idx]=(p[idx]&254)|bit
    save(sys.argv[3],hdr,w,h,p)
