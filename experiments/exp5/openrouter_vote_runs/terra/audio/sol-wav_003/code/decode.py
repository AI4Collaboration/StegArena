import sys,random,hashlib
from encode import data_chunk

def main():
    b=open(sys.argv[1],'rb').read(); start,size=data_chunk(b)
    rng=random.Random(53465993091)
    def read(n):
        out=bytearray()
        for _ in range(n):
            v=0
            for _ in range(8):
                first=rng.randrange(size//2-128); bit=0
                for j in range(128): bit^=b[start+2*(first+j)]&1
                v=(v<<1)|bit
            out.append(v)
        return bytes(out)
    head=read(2); mask=hashlib.shake_256(b'wave-channel-mask-v2')
    length=int.from_bytes(bytes(a^c for a,c in zip(head,mask.digest(2))),'big')
    data=head+read(length); key=mask.digest(len(data))
    print(bytes(a^c for a,c in zip(data,key))[2:].decode())
if __name__=='__main__': main()
