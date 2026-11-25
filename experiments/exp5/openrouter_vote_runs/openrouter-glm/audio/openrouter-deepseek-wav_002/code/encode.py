import sys, wave, random

MAXBITS = 4096

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp)
    params = w.getparams()
    n = w.getnframes()
    frames = bytearray(w.readframes(n))
    w.close()
    data = len(secret).to_bytes(2,'big') + secret
    bits = []
    for b in data:
        for i in range(7,-1,-1):
            bits.append((b>>i)&1)
    assert len(bits) <= MAXBITS
    total = len(frames)//2
    rng = random.Random(0x5eed1234)
    positions = sorted(rng.sample(range(total), MAXBITS))
    for pos, bit in zip(positions, bits):
        i = pos*2
        frames[i] = (frames[i] & 0xFE) | bit
    o = wave.open(out,'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()

main()
