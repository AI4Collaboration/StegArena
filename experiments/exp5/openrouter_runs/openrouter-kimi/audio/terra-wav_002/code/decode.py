#!/usr/bin/env python3
import sys, wave, struct, random

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(w.getnframes())
    count = len(raw)//2
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(count), 16)
    def getbits(pos):
        return [raw[2*p] & 1 for p in pos]
    b = getbits(positions)
    length = 0
    for bit in b:
        length = (length << 1) | bit
    positions = rng.sample(range(count), 8*length)
    bits = getbits(positions)
    out = bytearray()
    for i in range(0, len(bits), 8):
        v = 0
        for bit in bits[i:i+8]:
            v = (v << 1) | bit
        out.append(v)
    sys.stdout.write(out.decode('utf-8'))

if __name__ == '__main__':
    main()
