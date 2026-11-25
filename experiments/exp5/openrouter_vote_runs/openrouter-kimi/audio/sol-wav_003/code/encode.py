import sys, wave, random

def positions(n, count):
    rng = random.Random(0x6A09E667F3BCC909)
    used = set()
    while len(used) < count:
        used.add(rng.randrange(n))
    return sorted(used)

def main():
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        raw = bytearray(w.readframes(params.nframes))
    n = len(raw)//2
    ps = positions(n, len(bits))
    rng = random.Random(0xBB67AE8584CAA73B)
    for p, bit in zip(ps, bits):
        i = 2*p
        value = raw[i] | (raw[i+1] << 8)
        if (value & 1) != bit:
            if value == 0: value = 1
            elif value == 65535: value = 65534
            else: value = (value + 1) & 65535 if rng.randrange(2) else value - 1
            raw[i] = value & 255
            raw[i+1] = value >> 8
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(raw)

if __name__ == '__main__': main()
