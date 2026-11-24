#!/usr/bin/env python3
import sys, wave, random, struct

def positions(count, total):
    rng = random.Random(0x6A09E667F3BCC909)
    return rng.sample(range(44, total), count)

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    bits = ''.join(f'{b:08b}' for b in struct.pack('>I', len(payload)) + payload)
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE':
            raise ValueError('16-bit PCM WAV required')
        frames = w.readframes(params.nframes)
    data = bytearray(frames)
    # Remove any pre-existing LSB payload before sparse bit-plane embedding.
    for i in range(0, len(data), 2):
        data[i] &= 0xfe
    pos = positions(len(bits), len(data)//2)
    for p, bit in zip(pos, bits):
        i = 2*p
        data[i] = (data[i] & 0xfd) | (int(bit) << 1)
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(data)

if __name__ == '__main__':
    main()
