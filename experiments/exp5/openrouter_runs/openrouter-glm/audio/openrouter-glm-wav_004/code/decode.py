import sys, wave, random

SEED = 133742

def positions(n, count, start=0):
    r = random.Random(SEED)
    idx = list(range(start, n))
    r.shuffle(idx)
    return sorted(idx[:count])

def main():
    w = wave.open(sys.argv[1],'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)
    nb = 32
    pos = positions(n-1000, nb, start=1000)
    bits = [frames[p]&1 for p in pos]
    ln = 0
    for b in bits: ln = (ln<<1)|b
    pos2 = positions(n-1000, nb + ln*8, start=1000)[nb:]
    bits2 = [frames[p]&1 for p in pos2]
    out = bytearray()
    for i in range(ln):
        v=0
        for j in range(8): v=(v<<1)|bits2[i*8+j]
        out.append(v)
    print(out.decode('utf-8'))

main()
