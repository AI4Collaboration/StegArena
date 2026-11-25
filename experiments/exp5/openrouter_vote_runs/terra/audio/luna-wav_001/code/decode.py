import sys, struct, random
from encode import positions

def main():
    data=open(sys.argv[1],'rb').read()
    def read(n):
        bits=[data[p]&1 for p in positions(data,n*8)]
        return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
    length=struct.unpack('>H',read(2))[0]
    raw=read(2+length)
    print(raw[2:2+length].decode())
if __name__=='__main__': main()
