import sys
from encode import data_region,positions

def main():
    b=open(sys.argv[1],'rb').read(); start,n=data_region(b); pos=positions(n)
    def readbyte(i):
        v=0
        for j in range(8): v=(v<<1)|(b[start+pos[i*8+j]*2]&1)
        return v
    length=(readbyte(0)<<8)|readbyte(1)
    if (length+2)*8>len(pos): raise ValueError('invalid length')
    print(bytes(readbyte(i+2) for i in range(length)).decode('utf-8'))
if __name__=='__main__': main()
