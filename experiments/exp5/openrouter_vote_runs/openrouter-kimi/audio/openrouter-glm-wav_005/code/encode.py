#!/usr/bin/env python3
import sys,wave,array,math,struct,zlib
SEED=0x9b05688c2b3e6c1f; RATE=44100; FREQ=19000; BLOCK=15848

def prng(seed):
    x=seed
    while True:
        x=(x+0x9e3779b97f4a7c15)&0xffffffffffffffff
        z=x; z=((z^(z>>30))*0xbf58476d1ce4e5b9)&0xffffffffffffffff
        z=((z^(z>>27))*0x94d049bb133111eb)&0xffffffffffffffff
        yield (z^(z>>31))&0xffffffffffffffff

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
    src,secret,dst=sys.argv[1:]
    payload=struct.pack('>H',len(secret.encode()))+secret.encode()
    payload+=struct.pack('>I',zlib.crc32(payload)&0xffffffff)
    bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
    with wave.open(src,'rb') as w: params=w.getparams(); raw=w.readframes(w.getnframes())
    if params.sampwidth!=2 or params.nchannels!=2 or params.framerate!=RATE: raise ValueError('44.1 kHz stereo 16-bit PCM WAV required')
    a=array.array('h'); a.frombytes(raw)
    if sys.byteorder!='little': a.byteswap()
    n=len(a)//2; start=RATE//2
    if start+(len(bits)+1)*BLOCK>n: raise ValueError('message too long')
    g=prng(SEED)
    for k,b in enumerate([-1]+bits):
        off=start+k*BLOCK; sign=1 if b else -1
        for j in range(BLOCK):
            pn=1 if next(g)&1 else -1
            d=round(sign*pn*180*math.sin(2*math.pi*FREQ*j/RATE))
            if d:
                l=a[2*(off+j)]; r=a[2*(off+j)+1]
                dl=d//2; dr=d-dl
                a[2*(off+j)]=max(-32768,min(32767,l+dl))
                a[2*(off+j)+1]=max(-32768,min(32767,r+dr))
    if sys.byteorder!='little': a.byteswap()
    with wave.open(dst,'wb') as w: w.setparams(params); w.writeframes(a.tobytes())
if __name__=='__main__': main()
