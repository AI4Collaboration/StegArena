#!/usr/bin/env python3
import sys, wave, struct, random

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    data = b'WV01' + struct.pack('>H', len(payload)) + payload
    bits = [(byte >> (7-j)) & 1 for byte in data for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM WAV required')
        raw = bytearray(w.readframes(params.nframes))
    count = len(raw)//2
    if len(bits) > count:
        raise ValueError('message too large')
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(count), len(bits))
    for pos, bit in zip(positions, bits):
        off = pos*2
        value = raw[off] | (raw[off+1] << 8)
        value = (value & 0xfffe) | bit
        raw[off] = value & 0xff
        raw[off+1] = value >> 8
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(raw)

if __name__ == '__main__':
    main()
