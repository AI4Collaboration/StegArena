import sys, hashlib, struct, zlib, binascii

def positions(n, count):
    out=[]; seen=set(); counter=0
    while len(out)<count:
        digest=hashlib.sha256(b'dune-spread-v1'+struct.pack('>I',counter)).digest()
        counter+=1
        for off in range(0,32,4):
            p=int.from_bytes(digest[off:off+4],'big')%n
            if p not in seen:
                seen.add(p); out.append(p)
                if len(out)==count: return out

def readpng(path):
    raw=open(path,'rb').read(); assert raw[:8]==b'\x89PNG\r\n\x1a\n'
    off=8; dat=b''
    while off<len(raw):
        n=struct.unpack('>I',raw[off:off+4])[0]; typ=raw[off+4:off+8]; chunk=raw[off+8:off+8+n]; off+=n+12
        if typ==b'IHDR': w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunk); assert (depth,color,inter)==(8,2,0)
        elif typ==b'IDAT': dat+=chunk
    scan=zlib.decompress(dat); stride=w*3; vals=bytearray(); filters=[]; prev=bytearray(stride); pos=0
    for y in range(h):
        ft=scan[pos]; filters.append(ft); pos+=1; row=bytearray(scan[pos:pos+stride]); pos+=stride
        for x in range(stride):
            a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if ft==1: row[x]=(row[x]+a)&255
            elif ft==2: row[x]=(row[x]+b)&255
            elif ft==3: row[x]=(row[x]+((a+b)//2))&255
            elif ft==4:
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
                row[x]=(row[x]+pr)&255
            elif ft!=0: raise ValueError('filter')
        vals+=row; prev=row
    return w,h,vals,filters

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)
def main():
    src, secret, dst=sys.argv[1:4]; data=zlib.compress(secret.encode(),9)
    payload=b'\x7f\x53\x47\x31'+struct.pack('>H',len(data))+data+struct.pack('>I',zlib.crc32(data))
    bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
    w,h,vals,filters=readpng(src)
    for p,bit in zip(positions(len(vals),len(bits)),bits): vals[p]=(vals[p]&254)|bit
    stride=w*3; rows=[]
    for y in range(h):
        row=vals[y*stride:(y+1)*stride]; prev=vals[(y-1)*stride:y*stride] if y else bytearray(stride); ft=filters[y]; enc=bytearray(stride)
        for x in range(stride):
            a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            if ft==0: pr=0
            elif ft==1: pr=a
            elif ft==2: pr=b
            elif ft==3: pr=(a+b)//2
            else:
                q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
            enc[x]=(row[x]-pr)&255
        rows.append(bytes([ft])+bytes(enc))
    scan=b''.join(rows)
    out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(scan,9))+chunk(b'IEND',b'')
    open(dst,'wb').write(out)
if __name__=='__main__': main()
