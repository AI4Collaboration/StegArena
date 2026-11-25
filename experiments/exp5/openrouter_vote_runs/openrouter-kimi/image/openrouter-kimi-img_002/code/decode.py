import sys,struct,zlib

def main(path):
    data=open(path,'rb').read(); i=8; ids=[]; ih=None
    while i<len(data):
        n=struct.unpack('>I',data[i:i+4])[0]; t=data[i+4:i+8]; d=data[i+8:i+8+n]; i+=n+12
        if t==b'IHDR': ih=d
        if t==b'IDAT': ids.append(d)
    w,h,depth,ct,_,_,_=struct.unpack('>IIBBBBB',ih); assert depth==8 and ct==2
    raw=zlib.decompress(b''.join(ids)); stride=w*3; prev=bytearray(stride); pos=0; bits=[]
    for y in range(h):
        f=raw[pos]; pos+=1; scan=raw[pos:pos+stride]; pos+=stride; row=bytearray(stride)
        for x,v in enumerate(scan):
            a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if f==0:q=0
            elif f==1:q=a
            elif f==2:q=b
            elif f==3:q=(a+b)//2
            else:
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
                q=a if pa<=pb and pa<=pc else b if pb<=pc else c
            row[x]=(v+q)&255; bits.append(row[x]&1)
        prev=row
    out=bytearray()
    for j in range(0,len(bits),8):
        v=0
        for b in bits[j:j+8]:v=(v<<1)|b
        if v==0: break
        out.append(v)
    print(bytes(v ^ 0xa5 for v in out).decode())
if __name__=='__main__':main(sys.argv[1])
