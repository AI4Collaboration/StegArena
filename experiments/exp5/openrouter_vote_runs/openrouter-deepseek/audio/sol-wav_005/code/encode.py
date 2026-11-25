import sys, wave, random, struct

SEED = 0x5EED1234

def positions(nsamples, nbits):
    r = random.Random(SEED)
    return r.sample(range(nsamples), nbits)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        raw = bytearray(w.readframes(w.getnframes()))
    nsamples = len(raw) // 2
    header = struct.pack('>I', len(data))
    bits = []
    for b in header + data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    pos = positions(nsamples, len(bits))
    rng = random.Random(SEED ^ 0xABCDEF)
    for p, bit in zip(pos, bits):
        off = p * 2
        val = struct.unpack_from('<h', raw, off)[0]
        if (val & 1) != bit:
            # LSB matching: randomly +1 or -1
            if val == 32767:
                val -= 1
            elif val == -32768:
                val += 1
            elif rng.getrandbits(1):
                val += 1
            else:
                val -= 1
            struct.pack_into('<h', raw, off, val)
    with wave.open(outp, 'wb') as w:
        w.setparams(params)
        w.writeframes(bytes(raw))

if __name__ == '__main__':
    main()
