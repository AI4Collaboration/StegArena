import sys, wave, random

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp)
    params = w.getparams()
    n = w.getnframes()
    frames = bytearray(w.readframes(n))
    w.close()
    payload = len(secret).to_bytes(4,'big') + secret
    bits = []
    for b in payload:
        for i in range(7,-1,-1):
            bits.append((b>>i)&1)
    rng = random.Random(1337)
    positions = rng.sample(range(n), len(bits))
    step = params.sampwidth*params.nchannels
    for pos, bit in zip(positions, bits):
        idx = pos*step
        frames[idx] = frames[idx] & 0xFE | bit
    o = wave.open(out,'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()

main()
