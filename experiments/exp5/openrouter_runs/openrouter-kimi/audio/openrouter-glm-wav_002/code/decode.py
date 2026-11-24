#!/usr/bin/env python3
import sys,wave,struct,math,cmath
N=8192; START=100

def fft(a):
    n=len(a); j=0
    for i in range(1,n):
        bit=n>>1
        while j&bit: j^=bit; bit>>=1
        j^=bit
        if i<j: a[i],a[j]=a[j],a[i]
    length=2
    while length<=n:
        wl=cmath.exp(-2j*math.pi/length)
        for i in range(0,n,length):
            w=1+0j; half=length//2
            for k in range(i,i+half):
                u=a[k]; v=a[k+half]*w
                a[k]=u+v; a[k+half]=u-v; w*=wl
        length*=2
    return a

def main():
    with wave.open(sys.argv[1],'rb') as w:
        ch=w.getnchannels(); raw=w.readframes(N)
    spec=fft([struct.unpack_from('<h',raw,2*i*ch)[0]+0j for i in range(N)])
    bits=[1 if cmath.phase(spec[START+i])>math.pi/2 or cmath.phase(spec[START+i])<-math.pi/2 else 0 for i in range(16)]
    length=sum(b<<(15-i) for i,b in enumerate(bits))
    bits=[1 if cmath.phase(spec[START+i])>math.pi/2 or cmath.phase(spec[START+i])<-math.pi/2 else 0 for i in range(16+length*8)]
    out=bytearray(length)
    for i,b in enumerate(bits[16:]): out[i//8]|=b<<(7-i%8)
    print(out.decode())
if __name__=='__main__': main()
