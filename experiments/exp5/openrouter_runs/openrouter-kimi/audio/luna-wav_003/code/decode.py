#!/usr/bin/env python3
import sys, wave, array, hashlib

def getbits(samples, count):
    n=len(samples)
    return [(samples[(k*n)//count]&1) for k in range(count)]
def main():
    if len(sys.argv)!=2: raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1],'rb') as w:
        if w.getsampwidth()!=2: raise ValueError('16-bit PCM required')
        raw=w.readframes(w.getnframes())
    a=array.array('h'); a.frombytes(raw)
    if sys.byteorder!='little': a.byteswap()
    # Length is stored in the first 16 evenly spaced positions of the full payload.
    # Try plausible payload lengths and validate the cryptographic checksum.
    for length in range(0,4096):
        total=16+8*length+256
        if total>len(a): break
        bits=getbits(a,total)
        out=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,total,8))
        n=int.from_bytes(out[:2],'big')
        if n==length and hashlib.sha256(out[2:2+n]).digest()==out[2+n:]:
            sys.stdout.write(out[2:2+n].decode('utf-8'))
            return
    raise ValueError('no valid message found')
if __name__=='__main__': main()
