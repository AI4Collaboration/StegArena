#!/usr/bin/env python3
import sys,wave,array,math,struct,zlib
SEED=0x9b05688c2b3e6c1f; RATE=44100; FREQ=19000; BLOCK=15848

def prng(seed):
    x=seed
    while True:
        x=(x+0x9e3779b97f4a7c15)&0xffffffffffffffff
        z=x; z=((z^(z>>30))*0xbf58476d1ce4e5b9)&0xffffffffffffffff
        z=((z^(z>>27))*0x94d049bb133111eb)&0xffffffffffffffff
        yield (z^(z>>31))&0xffffffffffffffff

def main():
    if len(sys.argv)!=2: raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1],'rb') as w:
        if w.getsampwidth()!=2 or w.getnchannels()!=2 or w.getframerate()!=RATE: raise ValueError('44.1 kHz stereo 16-bit PCM WAV required')
        raw=w.readframes(w.getnframes())
    a=array.array('h'); a.frombytes(raw)
    if sys.byteorder!='little': a.byteswap()
    n=len(a)//2; start=RATE//2; g=prng(SEED)
    def bit(k):
        off=start+k*BLOCK; score=0.0
        for j in range(BLOCK):
            pn=1 if next(g)&1 else -1
            score+=(a[2*(off+j)]+a[2*(off+j)+1])*pn*math.sin(2*math.pi*FREQ*j/RATE)
        return int(score>0)
    if bit(0)!=1: raise ValueError('no embedded message')
    size=sum(bit(1+i)<<(15-i) for i in range(16))
    total=16+8*size+32
    if start+(total+1)*BLOCK>n: raise ValueError('truncated message')
    bits=[bit(1+i) for i in range(total)]
    data=bytes(sum(bits[j+i]<<(7-i) for i in range(8)) for j in range(0,total,8))
    msg=data[2:2+size]; crc=struct.unpack('>I',data[2+size:6+size])[0]
    if zlib.crc32(data[:2+size])&0xffffffff!=crc: raise ValueError('CRC mismatch')
    sys.stdout.write(msg.decode())
if __name__=='__main__': main()
