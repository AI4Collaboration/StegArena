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
    with wave.open(sys.argv[1], 'rb') as w:
        width = w.getsampwidth()
        samples = w.readframes(w.getnframes())
    n = len(samples)//width
    it = indices(n)
    def read(count):
        out = bytearray()
        for _ in range(count):
            b = 0
            for _ in range(8): b = (b << 1) | (samples[next(it)*width] & 1)
            out.append(b)
        return bytes(out)
    size = struct.unpack('>I', read(4))[0]
    if size > (n-32)//8: raise ValueError('invalid message length')
    print(read(size).decode('utf-8'))

if __name__ == '__main__': main()
