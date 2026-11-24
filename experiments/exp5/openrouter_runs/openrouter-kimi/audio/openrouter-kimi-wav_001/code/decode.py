#!/usr/bin/env python3
import sys, wave, random, hashlib, struct

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    count = len(raw)//2
    seed = int.from_bytes(hashlib.sha256(b'wav-sparse-v1').digest()[:8], 'big')
    rng = random.Random(seed)
    # Header is 40 bits; its positions determine where the remaining bits are read.
    header_positions = rng.sample(range(count), 40)
    hb = bytes(sum((int.from_bytes(raw[p*2:p*2+2], 'little', signed=True) & 1) << (7-i)
                   for i, p in enumerate(header_positions[j:j+8])) for j in range(0, 40, 8))
    if hb[:3] != b'WV1':
        raise ValueError('no embedded message')
    length = struct.unpack('>H', hb[3:5])[0]
    total = 9 + length
    positions = random.Random(seed).sample(range(count), total*8)
    data = bytes(sum((int.from_bytes(raw[p*2:p*2+2], 'little', signed=True) & 1) << (7-i)
                     for i, p in enumerate(positions[j:j+8])) for j in range(0, total*8, 8))
    if hashlib.sha256(data[:-4]).digest()[:4] != data[-4:]:
        raise ValueError('embedded message failed integrity check')
    sys.stdout.write(data[5:-4].decode('utf-8'))

if __name__ == '__main__':
    main()
