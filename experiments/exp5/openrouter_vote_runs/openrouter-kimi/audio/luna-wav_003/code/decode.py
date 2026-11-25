#!/usr/bin/env python3
import sys, wave, struct, random, hashlib
with wave.open(sys.argv[1], 'rb') as w:
    raw = w.readframes(w.getnframes())
count = len(raw)//2
rng = random.Random(0x6d3a79c51)
# Length is stored in the first 16 positions.
pos = rng.sample(range(4096, count), 16)
length = 0
for p in pos:
    length = (length << 1) | (struct.unpack_from('<h', raw, 2*p)[0] & 1)
total = 2 + length + 4
rng = random.Random(0x6d3a79c51)
pos = rng.sample(range(4096, count), total*8)
out = bytearray()
for i in range(0, len(pos), 8):
    b = 0
    for p in pos[i:i+8]: b = (b << 1) | (struct.unpack_from('<h', raw, 2*p)[0] & 1)
    out.append(b)
message = bytes(out[2:-4])
if hashlib.sha256(message).digest()[:4] != out[-4:]:
    raise SystemExit('message integrity check failed')
sys.stdout.write(message.decode('utf-8'))
