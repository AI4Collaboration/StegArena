import sys, wave, struct, random

SEED = 1337
STRIP = 4000  # randomize LSBs of first samples to remove any pre-existing message

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = len(secret.encode()).to_bytes(4,'big') + secret.encode()
    bits = [int(b) for b in ''.join(f'{x:08b}' for x in payload)]
    w = wave.open(inp)
    n, ch, sw, fr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
    samples = list(struct.unpack('<%dh' % (n*ch), w.readframes(n*ch*sw)))
    w.close()
    rng = random.Random(SEED)
    # strip pre-existing LSB message in the head region
    for i in range(min(STRIP, len(samples))):
        samples[i] = (samples[i] & ~1) | rng.randrange(2)
    total = len(samples)
    # sparse pseudo-random positions across whole file
    positions = rng.sample(range(STRIP, total), 544)
    positions.sort()
    for p, b in zip(positions, bits):
        samples[p] = (samples[p] & ~1) | b
    out = wave.open(outp,'wb')
    out.setnchannels(ch); out.setsampwidth(sw); out.setframerate(fr)
    out.writeframes(struct.pack('<%dh' % len(samples), *samples))
    out.close()

main()
