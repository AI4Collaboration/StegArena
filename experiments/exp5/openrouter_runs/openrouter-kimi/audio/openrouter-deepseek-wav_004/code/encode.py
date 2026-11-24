#!/usr/bin/env python3
import sys, wave, random

MAGIC = 0xA53C9E17
SEED = 0x6D2B79F5

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    if len(payload) > 65535:
        raise ValueError('secret too long')
    bits = [(MAGIC >> (31-i)) & 1 for i in range(32)]
    n = len(payload)
    bits += [(n >> (15-i)) & 1 for i in range(16)]
    bits += [(b >> (7-i)) & 1 for b in payload for i in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM WAV required')
        data = bytearray(w.readframes(params.nframes))
    count = len(data)//2
    if len(bits) > count:
        raise ValueError('audio too short')
    positions = random.Random(SEED).sample(range(count), len(bits))
    for pos, bit in zip(positions, bits):
        off = pos*2
        data[off] = (data[off] & 0xfe) | bit
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(data)

if __name__ == '__main__':
    main()
