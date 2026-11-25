#!/usr/bin/env python3
import sys, wave, struct, random, hashlib

def crypt(data):
    out=bytearray(); counter=0
    for i in range(0,len(data),32):
        key=hashlib.sha256(b'audio-position-key-7f31'+struct.pack('>I',counter)).digest()
        out.extend(a^b for a,b in zip(data[i:i+32],key)); counter+=1
    return bytes(out)

def main():
    src,secret,dst=sys.argv[1:4]
    payload=secret.encode()+b'\n'
    payload=b'STEG'+struct.pack('>H',len(payload))+payload+hashlib.sha256(payload).digest()[:8]
    payload=crypt(payload)
    bits=[(b>>(7-j))&1 for b in payload for j in range(8)]
    with wave.open(src,'rb') as w:
        params=w.getparams(); raw=w.readframes(w.getnframes())
    if params.sampwidth!=2: raise ValueError('16-bit PCM required')
    vals=list(struct.unpack('<%dh'%(len(raw)//2),raw))
    rng=random.Random(0x51A7C9)
    positions=rng.sample(range(len(vals)),len(bits))
    for p,b in zip(positions,bits): vals[p]=(vals[p]&~1)|b
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(struct.pack('<%dh'%len(vals),*vals))
if __name__=='__main__': main()
