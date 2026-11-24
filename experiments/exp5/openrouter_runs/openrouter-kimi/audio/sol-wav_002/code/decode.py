#!/usr/bin/env python3
import sys, wave, struct, random, zlib

def bits_from_samples(samples, channels, count):
    usable = len(samples)//channels
    block = 4096
    out=[]
    for j in range(count):
        rng=random.Random(0x51A7E+j*7919)
        start=j*block*channels
        end=(j+1)*block*channels
        score=0
        for k in range(start,end,channels):
            score += samples[k] * (1 if rng.getrandbits(1) else -1)
        out.append(1 if score>0 else 0)
    return out

def pack(bits):
    return bytes(sum(bits[i+j] << (7-j) for j in range(8)) for i in range(0,len(bits),8))

def main():
    with wave.open(sys.argv[1], 'rb') as w:
        channels=w.getparams().nchannels
        raw=w.readframes(w.getnframes())
    samples=struct.unpack('<%dh'%(len(raw)//2),raw)
    bits=bits_from_samples(samples,channels,48)
    header=pack(bits)
    if header[:4] != b'STGW': raise ValueError('no valid message found')
    n=struct.unpack('>H',header[4:6])[0]
    bits=bits_from_samples(samples,channels,(6+n+4)*8)
    payload=pack(bits)
    msg=payload[6:6+n]
    if zlib.crc32(msg)!=struct.unpack('>I',payload[6+n:10+n])[0]:
        raise ValueError('bad checksum')
    print(msg.decode('utf-8'))
if __name__=='__main__': main()
