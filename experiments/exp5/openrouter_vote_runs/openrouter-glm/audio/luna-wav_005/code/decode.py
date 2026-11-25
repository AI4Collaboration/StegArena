import sys, random, wave

MAXBITS = 4096

def main():
    f = sys.argv[1]
    w = wave.open(f,'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    rng = random.Random(123456789)
    positions = rng.sample(range(n), MAXBITS)
    bits = ''.join(str(frames[p*2] & 1) for p in positions)
    ln = int(bits[:32],2)
    db = bits[32:32+ln*8]
    data = bytes(int(db[i:i+8],2) for i in range(0,len(db),8))
    print(data.decode('utf-8'))

main()
