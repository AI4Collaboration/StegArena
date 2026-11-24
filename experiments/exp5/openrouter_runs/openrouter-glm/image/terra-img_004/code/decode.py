import sys, zlib, struct

def main():
    d=open(sys.argv[1],'rb').read()
    i=8; idat=b''; ihdr=None
    while i<len(d):
        ln,typ=struct.unpack('>I4s',d[i:i+8])
        data=d[i+8:i+8+ln]
        if typ==b'IHDR': ihdr=data
        elif typ==b'IDAT': idat+=data
        i+=12+ln
    raw=zlib.decompress(idat)
    w,h,bd,ct=struct.unpack('>IIBB',ihdr[:10])
    stride=w*3
    bits=[]
    idx=0; need=32
    def getbit():
        nonlocal idx
        row=idx//w; x=idx%w
        b=raw[row*stride+x*3+2]&1
        idx+=1
        return b
    n=0
    for _ in range(32): n=(n<<1)|getbit()
    out=bytearray()
    for _ in range(n):
        v=0
        for _ in range(8): v=(v<<1)|getbit()
        out.append(v)
    print(out.decode())

main()
