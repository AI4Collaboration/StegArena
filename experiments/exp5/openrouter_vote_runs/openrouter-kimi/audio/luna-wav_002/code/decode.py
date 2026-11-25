#!/usr/bin/env python3
import sys, wave, struct, random, hashlib

def main():
    with wave.open(sys.argv[1], 'rb') as w:
        raw = w.readframes(w.getnframes())
    samples = struct.unpack('<%dh' % (len(raw)//2), raw)
    # Read the length first, then the remaining bytes from the same stream.
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(len(samples)), 1024)
    n = int(''.join(str(samples[p] & 1) for p in positions), 2)
    total = 2 + n + 8
    positions = positions[:total * 8]
    vals = []
    for i in range(total):
        v = 0
        for p in positions[i*8:(i+1)*8]: v = (v << 1) | (samples[p] & 1)
        vals.append(v)
    data = bytes(vals[2:2+n])
    if hashlib.sha256(data).digest()[:8] != bytes(vals[2+n:]):
        raise ValueError('invalid payload')
    sys.stdout.write(data.decode('utf-8'))
if __name__ == '__main__': main()
