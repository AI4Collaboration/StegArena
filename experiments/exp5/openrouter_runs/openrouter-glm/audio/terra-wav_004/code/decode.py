import sys, wave, random

SEED = 1337

def main():
    inp = sys.argv[1]
    w = wave.open(inp,'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    rng = random.Random(SEED)
    pos32 = rng.sample(range(n), 32)
    lb = ''.join(str(frames[p*2]&1) for p in pos32)
    ln = int(lb,2)
    rng = random.Random(SEED)
    positions = rng.sample(range(n), 32+ln*8)
    bits = ''.join(str(frames[p*2]&1) for p in positions[32:])
    print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())

main()
