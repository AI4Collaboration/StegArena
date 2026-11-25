#!/usr/bin/env python3
import sys, wave, array, random, hashlib, struct

def stream(n, seed):
    out=bytearray(); c=0
    while len(out)<n:
        out.extend(hashlib.sha256(seed+struct.pack('>I',c)).digest()); c+=1
    return out[:n]

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst=sys.argv[1:]
    data=secret.encode('utf-8')
    body=struct.pack('>I',len(data))+data+hashlib.sha256(data).digest()
    key=b'audio-spread-v1-whitening'
    body=bytes(a^b for a,b in zip(body,stream(len(body),key)))
    bits=[(x>>(7-i))&1 for x in body for i in range(8)]
    with wave.open(src,'rb') as w:
        params=w.getparams(); raw=w.readframes(w.getnframes())
    if params.sampwidth!=2: raise ValueError('16-bit PCM required')
    samples=array.array('h'); samples.frombytes(raw)
    if sys.byteorder!='little': samples.byteswap()
    rng=random.Random(0x6a09e667f3bcc909)
    positions=rng.sample(range(44100,len(samples)),len(bits))
    for p,b in zip(positions,bits):
        if (samples[p]&1)!=b:
            if samples[p]==32767: samples[p]-=1
            elif samples[p]==-32768: samples[p]+=1
            else: samples[p]+=1 if rng.getrandbits(1) else -1
    if sys.byteorder!='little': samples.byteswap()
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(samples.tobytes())
if __name__=='__main__': main()
