#!/usr/bin/env python3
import sys, wave, struct, random, hashlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = struct.pack('>H', len(data)) + data
    payload += hashlib.sha256(data).digest()[:4]
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        raw = bytearray(w.readframes(params.nframes))
    count = len(raw)//2
    rng = random.Random(0x6d3a79c51)
    positions = rng.sample(range(4096, count), len(bits))
    for pos, bit in zip(positions, bits):
        i = 2*pos
        value = struct.unpack_from('<h', raw, i)[0]
        value = (value & ~1) | bit
        struct.pack_into('<h', raw, i, value)
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(raw)
if __name__ == '__main__': main()
