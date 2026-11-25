#!/usr/bin/env python3
import sys, wave, array, random, hashlib, struct

def stream(n, seed):
    out=bytearray(); c=0
    while len(out)<n:
        out.extend(hashlib.sha256(seed+struct.pack('>I',c)).digest()); c+=1
    return out[:n]

def main():
    if len(sys.argv)!=2: raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
    samples=array.array('h'); samples.frombytes(raw)
    if sys.byteorder!='little': samples.byteswap()
    rng=random.Random(0x6a09e667f3bcc909)
    # Length prefix determines the exact payload size.
    positions=rng.sample(range(44100,len(samples)),(4+10000+32)*8)
    prefix=bytes(sum((samples[p]&1)<<(7-i) for i,p in enumerate(positions[j:j+8])) for j in range(0,32,8))
    n=struct.unpack('>I',bytes(a^b for a,b in zip(prefix,stream(4,b'audio-spread-v1-whitening'))))[0]
    if n>10000: raise ValueError('invalid payload')
    total=4+n+32
    body=bytes(sum((samples[p]&1)<<(7-i) for i,p in enumerate(positions[j:j+8])) for j in range(0,total*8,8))
    body=bytes(a^b for a,b in zip(body,stream(total,b'audio-spread-v1-whitening')))
    data=body[4:4+n]
    if hashlib.sha256(data).digest()!=body[4+n:]: raise ValueError('payload checksum mismatch')
    print(data.decode('utf-8'))
if __name__=='__main__': main()
