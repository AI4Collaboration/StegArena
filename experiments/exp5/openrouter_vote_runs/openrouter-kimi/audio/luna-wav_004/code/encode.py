#!/usr/bin/env python3
import sys,wave,struct,hashlib
from array import array
BLOCK=1024
MAGIC=b'\x53\x54\x45\x47'
def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
    src,secret,dst=sys.argv[1:];msg=secret.encode()
    body=MAGIC+struct.pack('>H',len(msg))+msg+hashlib.sha256(msg).digest()[:8]
    bits=[(b>>j)&1 for b in body for j in range(7,-1,-1)]
    with wave.open(src,'rb') as w: p=w.getparams();raw=w.readframes(p.nframes)
    if p.sampwidth!=2: raise ValueError('16-bit PCM WAV required')
    a=array('h');a.frombytes(raw)
    if sys.byteorder!='little':a.byteswap()
    if len(a)//p.nchannels<len(bits)*BLOCK:raise ValueError('audio too short')
    for i,bit in enumerate(bits):
        off=(len(a)//p.nchannels-(len(bits)-i)*BLOCK)*p.nchannels
        parity=0
        for j in range(BLOCK):parity^=a[off+j*p.nchannels]&1
        if parity!=bit:
            k=off;a[k]=a[k]^1
    if sys.byteorder!='little':a.byteswap()
    with wave.open(dst,'wb') as w:w.setparams(p);w.writeframes(a.tobytes())
if __name__=='__main__':main()
