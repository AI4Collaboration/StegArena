#!/usr/bin/env python3
import sys, wave, array, random
with wave.open(sys.argv[1], 'rb') as w:
    raw = w.readframes(w.getnframes())
samples = array.array('h'); samples.frombytes(raw)
rng = random.Random(0x6A09E667F3BCC909)
pos = rng.sample(range(len(samples)), 16)
n = int.from_bytes(bytes(sum((samples[p]&1) << (7-j) for j,p in enumerate(pos[i:i+8])) for i in range(0,16,8)), 'big')
pos = rng.sample(range(len(samples)), n*8) if False else None
# Restart so payload positions immediately follow the length positions.
rng = random.Random(0x6A09E667F3BCC909)
positions = rng.sample(range(len(samples)), 16+n*8)[16:]
out = bytes(sum((samples[p]&1) << (7-j) for j,p in enumerate(positions[i:i+8])) for i in range(0,n*8,8))
sys.stdout.write(out.decode('utf-8'))
