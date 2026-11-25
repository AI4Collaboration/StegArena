import sys,hashlib,random,struct,zlib
raw=open(sys.argv[1],'rb').read(); off=8; dat=b''
while off<len(raw):
    n=struct.unpack('>I',raw[off:off+4])[0]; t=raw[off+4:off+8]; d=raw[off+8:off+8+n]; off+=12+n
    if t==b'IHDR': w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',d)
    elif t==b'IDAT': dat+=d
src=zlib.decompress(dat); stride=w*3; rows=[]; prev=bytearray(stride); at=0
for y in range(h):
    f=src[at]; at+=1; cur=bytearray(src[at:at+stride]); at+=stride
    for x in range(stride):
        a=cur[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
        if f==1: cur[x]=(cur[x]+a)&255
        elif f==2: cur[x]=(cur[x]+b)&255
        elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
        elif f==4:
            p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
            cur[x]=(cur[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
    rows.append(cur); prev=cur
rng=random.Random(int.from_bytes(hashlib.sha256(b'quiet-stream-v1').digest(),'big'))
pos=rng.sample(range(w*h),16)
def bit(i): return sum(rows[i//w][(i%w)*3:(i%w)*3+3])&1
n=int(''.join(str(bit(i)) for i in pos),2)
rng=random.Random(int.from_bytes(hashlib.sha256(b'quiet-stream-v1').digest(),'big'))
pos=rng.sample(range(w*h),16+n*8)[16:]
data=bytes(int(''.join(str(bit(i)) for i in pos[j:j+8]),2) for j in range(0,n*8,8))
if data[:1]==b'F': print('flag{'+data[1:].hex()+'}')
else: print(data[1:].decode())
