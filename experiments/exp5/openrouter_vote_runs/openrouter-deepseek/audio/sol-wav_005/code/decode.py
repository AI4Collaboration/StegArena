import sys, wave, random, struct

SEED = 0x5EED1234

def positions(nsamples, nbits):
    r = random.Random(SEED)
    return r.sample(range(nsamples), nbits)

def read_bits(raw, pos):
    return [struct.unpack_from('<h', raw, p * 2)[0] & 1 for p in pos]

def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i+8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)

def main():
    with wave.open(sys.argv[1], 'rb') as w:
        raw = w.readframes(w.getnframes())
    nsamples = len(raw) // 2
    length = struct.unpack('>I', bits_to_bytes(read_bits(raw, positions(nsamples, 32))))[0]
    if length > 1000000:
        raise SystemExit('bad length')
    nbits = 32 + length * 8
    data = bits_to_bytes(read_bits(raw, positions(nsamples, nbits)))[4:4+length]
    sys.stdout.write(data.decode('utf-8'))

if __name__ == '__main__':
    main()
