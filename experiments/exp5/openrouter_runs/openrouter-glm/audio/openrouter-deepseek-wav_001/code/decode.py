import sys, wave, struct, random

KEY = 0x9e3779b9

def main():
    w = wave.open(sys.argv[1], 'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    rng = random.Random(KEY)
    positions = []
    seen = set()
    need = 32
    while len(positions) < need:
        p = rng.randrange(n)
        if p not in seen:
            seen.add(p); positions.append(p)
    bits = ''.join(str(frames[2*p] & 1) for p in positions)
    ln = int(bits, 2)
    need = 32 + ln*8
    while len(positions) < need:
        p = rng.randrange(n)
        if p not in seen:
            seen.add(p); positions.append(p)
    bits = ''.join(str(frames[2*p] & 1) for p in positions[32:need])
    data = bytes(int(bits[j*8:j*8+8],2) for j in range(ln))
    print(data.decode())

main()
