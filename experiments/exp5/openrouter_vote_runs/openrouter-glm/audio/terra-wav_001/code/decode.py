import sys, wave, random

def main():
    f = sys.argv[1]
    w = wave.open(f,'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    samples = bytearray(frames)
    total = len(samples)//2
    rnd = random.Random(12345)
    allpos = rnd.sample(range(total), 32+8*4096)
    def getbit(pos):
        i = pos*2
        return (samples[i] | (samples[i+1]<<8)) & 1
    hb = bytearray()
    for k in range(4):
        b = 0
        for j in range(8):
            b = (b<<1) | getbit(allpos[k*8+j])
        hb.append(b)
    n = int.from_bytes(bytes(hb),'big')
    if n > 4096: raise SystemExit("bad header")
    out = bytearray()
    for k in range(n):
        b = 0
        for j in range(8):
            b = (b<<1) | getbit(allpos[32 + k*8 + j])
        out.append(b)
    print(out.decode())

main()
