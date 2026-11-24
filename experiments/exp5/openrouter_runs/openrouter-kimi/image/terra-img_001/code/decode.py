import sys,hashlib
from codec import *
def main():
    w,h,ct,ch,a=readpng(sys.argv[1]); assert ch>=3
    def getbits(n):
        pos=positions(n,w*h)
        return [(a[p*ch]&1) for p in pos]
    bits=getbits(40); hb=bytes(sum(bits[j+i]<<(7-i) for i in range(8)) for j in range(0,40,8)); hdr=bytes(x^y for x,y in zip(hb,stream(5)))
    if hdr[:3]!=b'QP1':raise ValueError('No message')
    n=int.from_bytes(hdr[3:5],'big'); total=n+13; bits=getbits(total*8); enc=bytes(sum(bits[j+i]<<(7-i) for i in range(8)) for j in range(0,total*8,8)); data=bytes(x^y for x,y in zip(enc,stream(total))); raw=data[5:5+n]
    if hashlib.sha256(raw).digest()[:8]!=data[5+n:]:raise ValueError('Bad message')
    print(raw.decode())
if __name__=='__main__':main()
