import sys, struct, zlib, hashlib

def chunk(t, d):
    return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d)&0xffffffff)

def main():
    src, secret, dst = sys.argv[1:4]
    png = open(src,'rb').read(); off=8; ids=[]
    while off < len(png):
        n=struct.unpack('>I',png[off:off+4])[0]; t=png[off+4:off+8]; d=png[off+8:off+8+n]; off+=n+12
        if t==b'IHDR': w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',d)
        if t==b'IDAT': ids.append(d)
    assert depth==8 and color==2 and interlace==0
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
    data=secret.encode(); payload=len(data).to_bytes(2,'big')+data
    bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
    seed=int.from_bytes(hashlib.sha256(b'fjord-message-v1').digest(),'big'); used=set(); n=w*h*3
    # Remove the pre-existing sequential LSB marker in the source image.
    for row in rows:
        for i in range(len(row)): row[i]=(row[i]&252)|((row[i]>>2)&3)
    for bit in bits:
        while True:
            seed=(6364136223846793005*seed+1442695040888963407)&((1<<64)-1); pos=seed%n
            if pos not in used: used.add(pos); break
        y,x=divmod(pos,stride); rows[y][x]=(rows[y][x]&253)|(bit<<1)
    for row in rows:
        for i in range(len(row)): row[i]=(row[i]&254)|((row[i]>>7)&1)
    out=b''.join(b'\0'+bytes(r) for r in rows)
    open(dst,'wb').write(png[:8]+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(out,9))+chunk(b'IEND',b''))
if __name__=='__main__': main()
