import sys, struct
from encode import data_chunk, positions

def main():
    b=open(sys.argv[1],'rb').read(); start,size=data_chunk(b); it=positions(size//2)
    def read_byte():
        v=0
        for _ in range(8): v=(v<<1)|(b[start+2*next(it)]&1)
        return v
    n=(read_byte()<<8)|read_byte()
    if (n+2)*8>size//2: raise ValueError('invalid length')
    print(bytes(read_byte() for _ in range(n)).decode('utf-8'))
if __name__=='__main__': main()
