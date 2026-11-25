#!/usr/bin/env python3
import sys, wave, array, math, hashlib, random
SEED = 0x6A09E667F3BCC909
BASE = 18000
SPACING = 100

def main():
    if len(sys.argv) != 2: raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1],'rb') as w:
        if w.getsampwidth()!=2 or w.getnchannels()!=2 or w.getframerate()!=44100: raise ValueError('unsupported WAV')
        samples=array.array('h');samples.frombytes(w.readframes(w.getnframes()))
    block=4096; packet_len=104
    rng=random.Random(SEED); phases=[rng.random()*2*math.pi for _ in range(packet_len*8)]
    out=bytearray()
    for b in range(packet_len*8):
        start=b*block; freq=BASE+(b%32)*SPACING; phase=phases[b]
        re=im=0.0
        for t in range(block):
            v=(samples[2*(start+t)]+samples[2*(start+t)+1])/2
            a=2*math.pi*freq*t/block+phase
            re+=v*math.sin(a); im+=v*math.cos(a)
        bit = re > 0
        if b%8==0: out.append(0)
        out[-1]=(out[-1]<<1)|bit
    packet=bytes(out);n=int.from_bytes(packet[:2],'big')
    if n!=70 or hashlib.sha256(packet[34:]).digest()!=packet[2:34]: raise ValueError('embedded message failed integrity check')
    sys.stdout.write(packet[34:].decode())
if __name__=='__main__':main()
