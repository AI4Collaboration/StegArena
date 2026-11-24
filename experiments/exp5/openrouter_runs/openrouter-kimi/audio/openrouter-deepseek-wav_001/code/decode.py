#!/usr/bin/env python3
import sys, wave, struct, hashlib, zlib

def positions(n, count, seed):
    out=[]; seen=set(); i=0
    while len(out)<count:
        h=hashlib.sha256(seed+i.to_bytes(8,'little')).digest()
        for j in range(0,32,8):
            p=int.from_bytes(h[j:j+8],'little')%n
            if p not in seen:
                seen.add(p); out.append(p)
                if len(out)==count: return out
        i+=1

def getbits(samples,n):
    return [samples[p]&1 for p in positions(len(samples),n,b'audio-message-v1')]

def main():
    with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
    samples=struct.unpack('<%dh'%(len(raw)//2),raw)
    b=getbits(samples,16)
    length=int(''.join(map(str,b)),2)
    if length>10000: raise ValueError('invalid message')
    bits=getbits(samples,16+8*length+32)[16:]
    data=bytes(sum(bits[i+k]<<(7-k) for k in range(8)) for i in range(0,len(bits),8))
    msg,check=data[:-4],struct.unpack('>I',data[-4:])[0]
    if zlib.crc32(msg)&0xffffffff != check: raise ValueError('checksum mismatch')
    print(msg.decode('utf-8'))
if __name__=='__main__': main()
