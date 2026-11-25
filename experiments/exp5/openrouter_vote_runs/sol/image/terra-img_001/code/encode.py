# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def positions(n,k):
    r=random.Random(98172531)
    seen=set()
    result=[]
    while len(result)<k:
        p=r.randrange(n)
        if p not in seen:
            seen.add(p)
            result.append(p)
    return result

def main():
    src,secret,dst=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    data=bytearray(im.tobytes())
    payload=secret.encode()
    payload=len(payload).to_bytes(2,'big')+payload
    for j,p in enumerate(positions(len(data),len(payload)*8)):
        data[p]=(data[p]&254)|((payload[j//8]>>(7-j%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(dst)
    import struct,zlib
    def chunks(raw):
        pos=8
        while pos<len(raw):
            size=int.from_bytes(raw[pos:pos+4],'big')
            yield raw[pos+4:pos+8],raw[pos+8:pos+8+size]
            pos+=size+12
    original=list(chunks(open(src,'rb').read()))
    encoded=list(chunks(open(dst,'rb').read()))
    compressed=b''.join(v for t,v in encoded if t==b'IDAT')
    def chunk(t,v):
        return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v))
    out=bytearray(b'\x89PNG\r\n\x1a\n')
    wrote=False
    for t,v in original:
        if t==b'IDAT':
            if wrote: continue
            v=compressed; wrote=True
        out.extend(chunk(t,v))
    open(dst,'wb').write(out)
if __name__=='__main__': main()
