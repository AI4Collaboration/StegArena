import sys, wave, random

def bits_of(data: bytes):
    for b in data:
        for i in range(7,-1,-1):
            yield (b>>i)&1

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode()
    n = len(payload)
    header = n.to_bytes(4,'big')
    data = header + payload
    bits = list(bits_of(data))
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    samples = bytearray(frames)
    total = len(samples)//2
    if len(bits) > total:
        raise SystemExit("too big")
    rnd = random.Random(12345)
    positions = rnd.sample(range(total), 32+8*4096)[:len(bits)]
    for pos, bit in zip(positions, bits):
        i = pos*2
        v = samples[i] | (samples[i+1]<<8)
        if bit:
            v |= 1
        else:
            v &= ~1
        samples[i] = v & 0xff
        samples[i+1] = (v>>8) & 0xff
    w = wave.open(outp,'wb')
    w.setparams(params)
    w.writeframes(bytes(samples))
    w.close()

main()
