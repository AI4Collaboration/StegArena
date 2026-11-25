import sys,struct,random,zlib

def main():
    b=open(sys.argv[1],'rb').read(); p=12
    while p+8<=len(b):
        name=b[p:p+4]; size=struct.unpack_from('<I',b,p+4)[0]; p+=8
        if name==b'data': break
        p+=size+(size&1)
    else: raise ValueError('no data')
    rng=random.Random(892355410); seen=set()
    def readbyte():
        v=0
        for _ in range(8):
            x=rng.randrange(size//2)
            while x in seen: x=rng.randrange(size//2)
            seen.add(x); v=(v<<1)|(b[p+2*x]&1)
        return v
    n=(readbyte()<<8)|readbyte()
    if n>size//16-6: raise ValueError('invalid length')
    payload=bytes(readbyte() for _ in range(n))
    checksum=bytes(readbyte() for _ in range(4))
    if zlib.crc32(payload)!=struct.unpack('>I',checksum)[0]: raise ValueError('invalid payload')
    print(payload.decode())
if __name__=='__main__': main()
