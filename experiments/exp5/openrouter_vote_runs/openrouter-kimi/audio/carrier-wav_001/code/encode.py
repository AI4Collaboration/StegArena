#!/usr/bin/env python3
import sys, wave, math, zlib
from array import array

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst=sys.argv[1:]
    data=secret.encode('utf-8')
    if len(data)>65535: raise ValueError('secret too long')
    payload=len(data).to_bytes(2,'big')+data
    raw=b'\x53\x47'+payload+zlib.crc32(payload).to_bytes(4,'big')
    bits=[(v>>(7-i))&1 for v in raw for i in range(8)]
    with wave.open(src,'rb') as w:
        if w.getsampwidth()!=2 or w.getframerate()!=44100: raise ValueError('requires 44.1kHz 16-bit WAV')
        params=w.getparams(); n=w.getnframes(); ch=w.getnchannels()
        pcm=array('h'); pcm.frombytes(w.readframes(n))
    if sys.byteorder!='little': pcm.byteswap()
    N=8820
    if len(bits)*N>n: raise ValueError('audio too short')
    tones=[]
    for freq in (19500,20500):
        tones.append([round(24*math.sin(math.pi*j/N)**2*math.sin(2*math.pi*freq*j/44100)) for j in range(N)])
    for k,bit in enumerate(bits):
        tone=tones[bit]; off=k*N*ch
        for j,v in enumerate(tone):
            p=off+j*ch
            for c in range(ch):
                q=p+c; val=pcm[q]+v
                pcm[q]=-32768 if val < -32768 else 32767 if val>32767 else val
    if sys.byteorder!='little': pcm.byteswap()
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(pcm.tobytes())
if __name__=='__main__': main()
