#!/usr/bin/env python3
import sys, wave, struct, math, cmath
N = 8192
START = 100

def fft(a, inverse=False):
    n=len(a); j=0
    for i in range(1,n):
        bit=n>>1
        while j & bit:
            j ^= bit; bit >>= 1
        j ^= bit
        if i<j: a[i],a[j]=a[j],a[i]
    length=2
    while length<=n:
        angle=(2 if inverse else -2)*math.pi/length
        wl=cmath.exp(1j*angle)
        for i in range(0,n,length):
            w=1+0j; half=length//2
            for k in range(i,i+half):
                u=a[k]; v=a[k+half]*w
                a[k]=u+v; a[k+half]=u-v; w*=wl
        length*=2
    if inverse:
        for i in range(n): a[i]/=n
    return a

def main():
    src,secret,dst=sys.argv[1:]
    payload=secret.encode(); data=len(payload).to_bytes(2,'big')+payload
    bits=[(b>>(7-i))&1 for b in data for i in range(8)]
    if len(bits)>N//2-START: raise ValueError('message too long')
    with wave.open(src,'rb') as w:
        params=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
    if params.sampwidth!=2 or params.nframes<N: raise ValueError('16-bit PCM required')
    ch=params.nchannels
    x=[struct.unpack_from('<h',raw,2*i*ch)[0]+0j for i in range(N)]
    spec=fft(x)
    for i,bit in enumerate(bits):
        k=START+i; mag=abs(spec[k]); phase=math.pi if bit else 0
        spec[k]=mag*cmath.exp(1j*phase); spec[N-k]=spec[k].conjugate()
    y=fft(spec,True)
    for i,v in enumerate(y):
        val=max(-32768,min(32767,round(v.real)))
        struct.pack_into('<h',raw,2*i*ch,val)
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(raw)
if __name__=='__main__': main()
