#!/usr/bin/env python3
import sys, wave, struct, hashlib, zlib

def positions(n, count, seed):
    # Deterministic pseudorandom sample positions, without replacement.
    out=[]; seen=set(); i=0
    while len(out)<count:
        h=hashlib.sha256(seed+i.to_bytes(8,'little')).digest()
        for j in range(0,32,8):
            p=int.from_bytes(h[j:j+8],'little')%n
            if p not in seen:
                seen.add(p); out.append(p)
                if len(out)==count: return out
        i+=1
    return out

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
    src,secret,dst=sys.argv[1:]
    data=secret.encode('utf-8')
    payload=struct.pack('>H',len(data))+data+struct.pack('>I',zlib.crc32(data)&0xffffffff)
    bits=[(b>>(7-k))&1 for b in payload for k in range(8)]
    with wave.open(src,'rb') as w:
        params=w.getparams(); raw=w.readframes(w.getnframes())
    if params.sampwidth!=2: raise ValueError('16-bit PCM required')
    samples=list(struct.unpack('<%dh'%(len(raw)//2),raw))
    pos=positions(len(samples),len(bits),b'audio-message-v1')
    for p,b in zip(pos,bits): samples[p]=(samples[p]&~1)|b
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(struct.pack('<%dh'%len(samples),*samples))
if __name__=='__main__': main()
