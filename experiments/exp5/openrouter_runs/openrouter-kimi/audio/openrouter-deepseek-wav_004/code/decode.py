#!/usr/bin/env python3
import sys, wave, random

MAGIC = 0xA53C9E17
SEED = 0x6D2B79F5

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM WAV required')
        data = w.readframes(w.getnframes())
    count = len(data)//2
    rng = random.Random(SEED)
    positions = rng.sample(range(count), 48)
    vals = [data[p*2] & 1 for p in positions]
    magic = sum(v << (31-i) for i,v in enumerate(vals[:32]))
    if magic != MAGIC:
        raise ValueError('no embedded message found')
    n = sum(v << (15-i) for i,v in enumerate(vals[32:48]))
    positions = rng.sample(range(count), n*8) if False else None
    # random.sample consumes state according to requested length, so regenerate the
    # complete position sequence exactly as the encoder did.
    positions = random.Random(SEED).sample(range(count), 48+n*8)[48:]
    out = bytearray()
    for j in range(n):
        out.append(sum((data[p*2]&1) << (7-i) for i,p in enumerate(positions[j*8:(j+1)*8])))
    sys.stdout.buffer.write(out)
    sys.stdout.buffer.write(b'\n')

if __name__ == '__main__':
    main()
