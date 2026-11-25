import sys,struct
from encode import positions,mask

def main():
    data=open(sys.argv[1],'rb').read()
    start=data.index(b'data')+8
    length=struct.unpack_from('<I',data,start-4)[0]
    # Sampling with a fixed maximum count preserves the prefix of positions.
    def read(n):
        b=bytearray(n)
        for j,p in enumerate(positions(length,n*8)):
            b[j//8]|=(data[start+2*p]&1)<<(j%8)
        return bytes(x^y for x,y in zip(b,mask(n)))
    size=struct.unpack('<H',read(2))[0]
    print(read(size+2)[2:].decode())
if __name__=='__main__':main()
