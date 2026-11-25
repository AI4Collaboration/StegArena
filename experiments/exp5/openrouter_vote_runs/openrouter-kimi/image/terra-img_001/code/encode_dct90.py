import sys,struct,zlib,random,math

def read_png(path):
    data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'
    p=8; raw=b''
    while p<len(data):
        n=struct.unpack('>I',data[p:p+4])[0]; typ=data[p+4:p+8]; val=data[p+8:p+8+n]; p+=12+n
        if typ==b'IHDR': w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',val); assert depth==8 and color==2 and inter==0
        elif typ==b'IDAT': raw+=val
        elif typ==b'IEND': break
    dec=zlib.decompress(raw); stride=w*3; rows=[]; prev=bytearray(stride); q=0
    for y in range(h):
        f=dec[q]; q+=1; cur=bytearray(dec[q:q+stride]); q+=stride
        for x in range(stride):
            a=cur[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if f==1: cur[x]=(cur[x]+a)&255
            elif f==2: cur[x]=(cur[x]+b)&255
            elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
            elif f==4:
                pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
                cur[x]=(cur[x]+pr)&255
        rows.append(cur); prev=cur
    return w,h,b''.join(rows)

def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
C=[[math.cos((2*x+1)*u*math.pi/16) for x in range(8)] for u in range(8)]
def coef(block,u,v):
    s=0.0
    for y in range(8):
        for x in range(8): s+=block[y][x]*C[u][x]*C[v][y]
    return s*(0.353553390593 if u==0 else 0.5)*(0.353553390593 if v==0 else 0.5)
def positions(w,h):
    p=[(x,y) for y in range(h//8) for x in range(w//8)]; random.Random(731942).shuffle(p); return p

def main():
    inp,secret,out=sys.argv[1:4]; w,h,pix=read_png(inp); a=bytearray(pix)
    payload=zlib.compress(secret.encode(),9); body=b'DCT2'+struct.pack('>I',len(payload))+payload
    body+=struct.pack('>I',zlib.crc32(body)&0xffffffff)
    bits=[(b>>(7-j))&1 for b in body for j in range(8)]; pos=positions(w,h); assert len(bits)*5<=len(pos)
    for k,bit in enumerate(bits):
      for rep in range(5):
        bx,by=pos[k*5+rep]; block=[[float(a[((by*8+y)*w+bx*8+x)*3+2]) for x in range(8)] for y in range(8)]
        u1,v1,u2,v2=3,4,4,3; c1=coef(block,u1,v1); c2=coef(block,u2,v2); target=90.0
        delta=(target-(c1-c2))/2 if bit else (-target-(c1-c2))/2
        for y in range(8):
          for x in range(8):
            d=delta*(C[u1][x]*C[v1][y]-C[u2][x]*C[v2][y])*0.5
            idx=((by*8+y)*w+bx*8+x)*3+2; a[idx]=max(0,min(255,round(a[idx]+d)))
    raw=b''.join(b'\0'+a[y*w*3:(y+1)*w*3] for y in range(h))
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b'')
    open(out,'wb').write(png)
if __name__=='__main__': main()
