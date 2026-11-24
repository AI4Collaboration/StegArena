import sys, wave, random
with wave.open(sys.argv[1], 'rb') as w:
    p = w.getparams(); frames = w.readframes(w.getnframes())
if p.sampwidth != 2: raise ValueError('expected 16-bit audio')
# random.sample's output depends on the requested length, so reproduce the
# initial header using the same sequential random position generation instead.
r = random.Random(81734052891)
# sample() uses a set-based selection for these small payloads, independent of k.
positions = r.sample(range(len(frames)//2), 16)
length = 0
for pos in positions: length = (length << 1) | (frames[pos*2] & 1)
positions = random.Random(81734052891).sample(range(len(frames)//2), (length+2)*8)
out = bytearray()
for i in range(16,len(positions),8):
    b=0
    for pos in positions[i:i+8]: b=(b<<1)|(frames[pos*2]&1)
    out.append(b)
print(out.decode('utf-8'))
