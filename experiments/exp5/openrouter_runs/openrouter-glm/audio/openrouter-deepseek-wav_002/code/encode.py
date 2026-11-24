import sys, wave, random, hashlib

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    nframes = params.nframes
    raw = bytearray(w.readframes(nframes))
    w.close()
    data = secret.encode('utf-8')
    # payload: 4-byte length + data
    payload = len(data).to_bytes(4,'big') + data
    bits = []
    for b in payload:
        for i in range(7,-1,-1):
            bits.append((b>>i)&1)
    n = len(raw)//2  # samples (16-bit)
    rng = random.Random(hashlib.sha256(b'stego-seed').hexdigest())
    positions = sorted(rng.sample(range(n), 4096))[:len(bits)]
    positions.sort()
    for pos, bit in zip(positions, bits):
        idx = pos*2
        v = raw[idx] | (raw[idx+1]<<8)
        if v & 1 != bit:
            v ^= 1
        raw[idx] = v & 0xff
        raw[idx+1] = (v>>8) & 0xff
    w = wave.open(outp, 'wb')
    w.setparams(params)
    w.writeframes(bytes(raw))
    w.close()

main()
