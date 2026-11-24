import sys, wave, random

def main():
    with wave.open(sys.argv[1], 'rb') as f:
        if f.getsampwidth() != 2: raise ValueError('16-bit PCM required')
        data = f.readframes(f.getnframes())
    # random.sample's prefix depends on sample size, so obtain length with separate fixed positions
    # Instead regenerate positions using a stream of unique random indexes.
    n = len(data)//2
    rng = random.Random(84927145)
    # encoder uses sample with different sizes; sample algorithm has same prefix for sparse samples.
    positions = rng.sample(range(1024, n), 16)
    length = 0
    for p in positions: length = (length << 1) | (data[2*p]&1)
    if length > 65535 or (length+2)*8 > n: raise ValueError('invalid length')
    positions = random.Random(84927145).sample(range(1024, n), (length+2)*8)
    out = bytearray(length)
    for j,p in enumerate(positions[16:]): out[j//8] |= (data[2*p]&1) << (7-j%8)
    print(out.decode('utf-8'))
if __name__ == '__main__': main()
