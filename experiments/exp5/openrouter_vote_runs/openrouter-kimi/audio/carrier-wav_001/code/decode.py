#!/usr/bin/env python3
import sys, wave, math, zlib
from array import array

def main():
    if len(sys.argv)!=2: raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1],'rb') as w:
        if w.getsampwidth()!=2 or w.getframerate()!=44100: raise ValueError('requires 44.1kHz 16-bit WAV')
        ch=w.getnchannels(); pcm=array('h'); pcm.frombytes(w.readframes(w.getnframes()))
    if sys.byteorder!='little': pcm.byteswap()
    N=8820; count=len(pcm)//ch//N
    tones=[[math.sin(math.pi*j/N)**2*math.sin(2*math.pi*f*j/44100) for j in range(N)] for f in (19500,20500)]
    bits=[]
    for k in range(count):
        off=k*N*ch; scores=[0.0,0.0]
        for j in range(N):
            v=sum(pcm[off+j*ch:off+j*ch+ch])/ch
            scores[0]+=v*tones[0][j]; scores[1]+=v*tones[1][j]
        bits.append(int(scores[1]>scores[0]))
    raw=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits)-7,8))
    if raw[:2]!=b'\x53\x47': raise ValueError('hidden message not found')
    n=int.from_bytes(raw[2:4],'big'); end=4+n; payload=raw[2:end]
    if len(raw)<end+4 or zlib.crc32(payload).to_bytes(4,'big')!=raw[end:end+4]: raise ValueError('CRC mismatch')
    print(raw[4:end].decode('utf-8'))
if __name__=='__main__': main()
