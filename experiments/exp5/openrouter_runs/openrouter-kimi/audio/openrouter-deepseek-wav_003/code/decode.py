#!/usr/bin/env python3
import sys, wave, struct, hashlib, random

def main():
    if len(sys.argv) != 2: raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        raw = w.readframes(w.getnframes())
    x = struct.unpack('<%dh' % (len(raw)//2), raw)
    chip = 256
    rng = random.Random(int.from_bytes(hashlib.sha256(b'audio-watermark-v1').digest()[:8], 'little'))
    pn = [1 if rng.getrandbits(1) else -1 for _ in range(chip)]
    def bit(k):
        votes = 0
        for rep in range(15):
            base = (k*15+rep)*chip*2
            votes += 1 if sum(pn[j]*(x[base+2*j]+x[base+2*j+1]) for j in range(chip)) >= 0 else -1
        return votes >= 0
    length = sum(bit(k) << k for k in range(8))
    if length > 200: raise ValueError('watermark not found')
    out = bytearray()
    for i in range(length):
        out.append(sum(bit(8+i*8+k) << k for k in range(8)))
    sys.stdout.buffer.write(out+b'\n')
if __name__ == '__main__': main()
