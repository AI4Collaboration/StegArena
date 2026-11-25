import sys, wave, random, struct

def indices(n):
    r = random.Random(0x63294a209bdefa13)
    seen = set()
    while True:
        x = r.randrange(n)
        if x not in seen:
            seen.add(x)
            yield x

def main():
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = struct.pack('>I', len(data)) + data
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        samples = bytearray(w.readframes(params.nframes))
    width = params.sampwidth
    n = len(samples) // width
    if len(payload)*8 > n: raise ValueError('message too long')
    it = indices(n)
    for byte in payload:
        for bit in range(7, -1, -1):
            pos = next(it)*width
            samples[pos] = (samples[pos] & 0xfe) | ((byte >> bit) & 1)
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples)

if __name__ == '__main__': main()
