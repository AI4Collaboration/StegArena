import sys, struct, zlib, hashlib

def main():
    png=open(sys.argv[1],'rb').read(); off=8; ids=[]
    while off<len(png):
        n=struct.unpack('>I',png[off:off+4])[0]; t=png[off+4:off+8]; d=png[off+8:off+8+n]; off+=n+12
        if t==b'IHDR': w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',d)
        if t==b'IDAT': ids.append(d)
    raw=zlib.decompress(b''.join(ids)); stride=w*3; rows=[]; prev=bytearray(stride); p=0
    for y in range(h):
        f=raw[p]; p+=1; cur=bytearray(raw[p:p+stride]); p+=stride
        for x in range(stride):
            a=cur[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if f==1: cur[x]=(cur[x]+a)&255
            elif f==2: cur[x]=(cur[x]+b)&255
            elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
            elif f==4:
                q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c)
                cur[x]=(cur[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
        rows.append(cur); prev=cur
    px=b''.join(rows); n=len(px); seed=int.from_bytes(hashlib.sha256(b'fjord-message-v1').digest(),'big'); used=set()
    def positions():
        nonlocal seed
        while True:
            while True:
                seed=(6364136223846793005*seed+1442695040888963407)&((1<<64)-1); pos=seed%n
                if pos not in used: used.add(pos); yield pos; break
    gen=positions()
    def read(nbytes):
        out=bytearray()
        for _ in range(nbytes):
            v=0
            for _ in range(8): v=(v<<1)|((px[next(gen)]>>1)&1)
            out.append(v)
        return bytes(out)
    size=int.from_bytes(read(2),'big'); sys.stdout.write(read(size).decode())
if __name__=='__main__': main()
