import sys, struct, zlib
from encode import data_region, positions, crypt

def main():
    b=open(sys.argv[1],'rb').read(); start,size=data_region(b); ps=positions(size)
    def read(n):
        out=bytearray()
        for _ in range(n):
            x=0
            for _ in range(8): x=(x<<1)|(b[start+next(ps)]&1)
            out.append(x)
        return bytes(out)
    header=read(2)
    length=struct.unpack('>H',crypt(header))[0]
    if (length+6)*8>size//2: raise ValueError('bad length')
    decoded=crypt(header+read(length+4))
    secret=decoded[2:-4]; crc=struct.unpack('>I',decoded[-4:])[0]
    if zlib.crc32(secret)!=crc: raise ValueError('bad checksum')
    print(secret.decode('utf-8'))
if __name__=='__main__': main()
