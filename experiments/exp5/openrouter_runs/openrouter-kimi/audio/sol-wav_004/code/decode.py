#!/usr/bin/env python3
import sys, wave, random, struct

def positions(count, total):
    rng = random.Random(0x6A09E667F3BCC909)
    return rng.sample(range(44, total), count)

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM WAV required')
        data = w.readframes(w.getnframes())
    total = len(data)//2
    pos = positions(32, total)
    n = int(''.join(str((data[2*p] >> 1) & 1) for p in pos), 2)
    if n > 100000:
        raise ValueError('invalid message length')
    pos = positions(32 + 8*n, total)[32:]
    raw = bytes(int(''.join(str((data[2*p] >> 1) & 1) for p in pos[i:i+8]), 2) for i in range(0, 8*n, 8))
    print(raw.decode('utf-8'))

if __name__ == '__main__':
    main()
