#!/usr/bin/env python3
import sys,wave,array,random,math
C=[[math.cos((2*x+1)*u*math.pi/16)*(math.sqrt(1/8) if u==0 else .5) for x in range(8)] for u in range(8)]
def coef(a):
    t=[sum(C[4][x]*a[y][x] for x in range(8)) for y in range(8)]
    return sum(C[4][y]*t[y] for y in range(8))
def main():
    with wave.open(sys.argv[1],'rb') as w:
        p=w.getparams();raw=w.readframes(p.nframes)
    s=array.array('h');s.frombytes(raw)
    if sys.byteorder!='little':s.byteswap()
    rng=random.Random(0xD67A);chosen=rng.sample(range(p.nframes//8),600)
    bits=[]
    for bi in chosen:
        start=bi*8*p.nchannels
        a=[[float(s[start+(y*8+x)*p.nchannels]) for x in range(8)] for y in range(8)]
        bits.append(round(coef(a)/24.0)&1)
    def byte(i):return sum(bits[i*8+j]<<(7-j) for j in range(8))
    n=sum(byte(i)<<(24-8*i) for i in range(4))
    if not 0<n<=60:raise ValueError('invalid message')
    print(bytes(byte(i) for i in range(4,4+n)).decode())
if __name__=='__main__':main()
