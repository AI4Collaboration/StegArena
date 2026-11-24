import sys, wave, random

SEED = 1337

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    n = len(frames)//2
    bits = ''.join(f'{b:08b}' for b in payload)
    rng = random.Random(SEED)
    positions = rng.sample(range(n), len(bits))
    # embed each bit as the parity of a small group of samples (majority-ish: set group parity)
    # simple robust scheme: bit b at position p -> set LSB of sample p to b, and also
    # randomize LSBs of all other samples to make plane look random.
    for p,b in zip(positions, bits):
        i = p*2
        frames[i] = (frames[i] & 0xFE) | int(b)
    # randomize remaining LSBs
    others = set(range(n)) - set(positions)
    for p in others:
        i = p*2
        frames[i] = (frames[i] & 0xFE) | rng.randint(0,1)
    w = wave.open(outp,'wb')
    w.setparams(params)
    w.writeframes(bytes(frames))
    w.close()

main()
