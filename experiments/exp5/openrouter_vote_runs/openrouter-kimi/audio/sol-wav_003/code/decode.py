import sys, wave, random

def positions(n, count):
    rng = random.Random(0x6A09E667F3BCC909)
    used = set()
    while len(used) < count:
        used.add(rng.randrange(n))
    return sorted(used)

def main():
    with wave.open(sys.argv[1], 'rb') as w:
        raw = w.readframes(w.getnframes())
    n = len(raw)//2
    bits = [raw[2*p] & 1 for p in positions(n, 70*8)]
    out = bytearray()
    for i in range(0, len(bits), 8):
        v = 0
        for b in bits[i:i+8]: v = (v << 1) | b
        out.append(v)
    sys.stdout.write(out.decode('utf-8'))

if __name__ == '__main__': main()
