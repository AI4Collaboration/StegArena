import sys, wave, random, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    w = wave.open(inp)
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    bits = []
    for b in data:
        for i in range(8):
            bits.append((b>>i)&1)
    hdr = []
    L = len(data)
    for i in range(32):
        hdr.append((L>>i)&1)
    payload = hdr + bits
    rnd = random.Random(0x5eed1234)
    positions = [rnd.randrange(n) for _ in range(len(payload))]
    ba = bytearray(frames)
    for p, bit in zip(positions, payload):
        ba[p*2] = (ba[p*2] & 0xFE) | bit
    o = wave.open(outp, 'wb')
    o.setparams(params)
    o.writeframes(bytes(ba))
    o.close()

main()
