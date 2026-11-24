import sys,random
from encode import data_chunk

def main():
    data=open(sys.argv[1],'rb').read(); start,size=data_chunk(data)
    rng=random.Random(0x62481399aabbeeff); seen=set()
    def getbyte():
        value=0
        for _ in range(8):
            while True:
                j=rng.randrange(size//2)
                if j not in seen: seen.add(j); break
            value=(value<<1)|(data[start+2*j]&1)
        return value
    length=(getbyte()<<8)|getbyte()
    print(bytes(getbyte() for _ in range(length)).decode('utf-8'))
if __name__=='__main__': main()
