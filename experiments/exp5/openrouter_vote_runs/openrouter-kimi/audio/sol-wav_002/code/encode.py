#!/usr/bin/env python3
import sys, wave, array, random, math
N=8
C=[[math.cos((2*x+1)*u*math.pi/16)*(math.sqrt(1/8) if u==0 else .5) for x in range(8)] for u in range(8)]
def dct2(a):
    t=[[sum(C[u][x]*a[y][x] for x in range(8)) for u in range(8)] for y in range(8)]
    return [[sum(C[v][y]*t[y][u] for y in range(8)) for u in range(8)] for v in range(8)]
def idct2(a):
    t=[[sum(C[v][y]*a[v][u] for v in range(8)) for u in range(8)] for y in range(8)]
    return [[sum(C[u][x]*t[y][u] for u in range(8)) for y in range(8)] for x in range(8)]
def main():
    src,secret,dst=sys.argv[1:]
    data=secret.encode(); payload=len(data).to_bytes(4,'big')+data
    bits=[(b>>(7-j))&1 for b in payload for j in range(8)]
    with wave.open(src,'rb') as w:
        p=w.getparams(); raw=w.readframes(p.nframes)
    if p.sampwidth!=2: raise ValueError('16-bit PCM required')
    s=array.array('h');s.frombytes(raw)
    if sys.byteorder!='little':s.byteswap()
    blocks=p.nframes//8
    rng=random.Random(0xD67A); chosen=rng.sample(range(blocks),len(bits))
    step=24.0
    for bi,bit in zip(chosen,bits):
        start=bi*8*p.nchannels
        a=[[float(s[start+(y*8+x)*p.nchannels]) for x in range(8)] for y in range(8)]
        f=dct2(a); q=round(f[4][5]/step)
        candidates=[q-1,q,q+1]; q=min((v for v in candidates if (v&1)==bit),key=lambda v:abs(v*step-f[4][5]))
        f[4][5]=q*step; a=idct2(f)
        for y in range(8):
            for x in range(8):s[start+(y*8+x)*p.nchannels]=max(-32768,min(32767,round(a[y][x])))
    if sys.byteorder!='little':s.byteswap()
    with wave.open(dst,'wb') as w:w.setparams(p);w.writeframes(s.tobytes())
if __name__=='__main__':main()
