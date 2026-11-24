import wave, sys, random
with wave.open(sys.argv[1], 'rb') as w:
    width = w.getsampwidth()
    audio = w.readframes(w.getnframes())
rng = random.Random(0x42b7a916)
# random.sample's prefix depends on sample size; reconstruct the 16-bit length separately
# Encoder instead uses a fixed sample count, independent of payload size.
positions = rng.sample(range(len(audio)//width), 16)
length = 0
for pos in positions: length = (length << 1) | ((audio[pos*width] >> 3) & 1)
positions = random.Random(0x42b7a916).sample(range(len(audio)//width), (length+2)*8)
b = bytearray(length)
for i, pos in enumerate(positions[16:]): b[i//8] |= ((audio[pos*width] >> 3)&1) << (7-i%8)
print(b.decode('utf-8'))
