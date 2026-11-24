import sys,struct
from encode import region,positions

def main():
    data=open(sys.argv[1],'rb').read(); start,size=region(data); n=size//2
    def read(count):
        bits=(data[start+p*2]&1 for p in positions(n,count*8))
        return bytes(sum(next(bits)<<(7-k) for k in range(8)) for _ in range(count))
    length=struct.unpack('>H',read(2))[0]
    if length>1022: raise ValueError('invalid length')
    print(read(length+2)[2:].decode())
if __name__=='__main__': main()
