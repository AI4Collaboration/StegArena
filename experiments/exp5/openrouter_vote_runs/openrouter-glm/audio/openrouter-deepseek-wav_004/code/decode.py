import sys, wave

def main():
    w = wave.open(sys.argv[1],'rb')
    n = w.getnframes()
    data = w.readframes(n)
    w.close()
    total = len(data)//2
    seed = 123456789
    used = set()
    def nextpos():
        nonlocal seed
        while True:
            seed = (seed*1103515245 + 12345) & 0x7fffffff
            p = seed % total
            if p not in used:
                used.add(p); return p
    # read 32 bits length
    bits=''
    for _ in range(32):
        bits += str(data[2*nextpos()] & 1)
    ln = int(bits,2)
    bits=''
    for _ in range(ln*8):
        bits += str(data[2*nextpos()] & 1)
    print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
main()
