import sys, wave, struct, random

SEED = 1337
STRIP = 4000

def main():
    w = wave.open(sys.argv[1])
    n, ch, sw = w.getnframes(), w.getnchannels(), w.getsampwidth()
    samples = struct.unpack('<%dh' % (n*ch), w.readframes(n*ch*sw))
    w.close()
    rng = random.Random(SEED)
    for i in range(min(STRIP, len(samples))):
        rng.randrange(2)
    positions = sorted(rng.sample(range(STRIP, len(samples)), 544))
    bits = ''.join(str(samples[p] & 1) for p in positions)
    ln = int(bits[:32], 2)
    data_bits = bits[32:32 + ln*8]
    data = bytes(int(data_bits[i:i+8],2) for i in range(0,len(data_bits),8))
    print(data.decode())

main()
