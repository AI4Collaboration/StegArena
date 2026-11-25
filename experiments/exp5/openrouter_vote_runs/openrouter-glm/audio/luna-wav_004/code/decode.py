import sys, wave, random

def main():
    w = wave.open(sys.argv[1])
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    rnd = random.Random(0x5eed1234)
    ps = [rnd.randrange(n) for _ in range(32)]
    L = 0
    for i,p in enumerate(ps):
        L |= (frames[p*2]&1)<<i
    if L<=0 or L>1000:
        print(""); return
    ps = ps + [rnd.randrange(n) for _ in range(8*L)]
    data = bytearray(L)
    for i in range(L):
        b=0
        for j in range(8):
            b |= (frames[ps[32+i*8+j]*2]&1)<<j
        data[i]=b
    print(data.decode())

main()
