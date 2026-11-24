import sys, wave, hashlib

def main():
    w = wave.open(sys.argv[1])
    n = w.getnframes()
    frames = w.readframes(n)
    w.close()
    seed = int.from_bytes(hashlib.sha256(b'stego').digest()[:8],'big')
    x = seed
    pos = []
    used = set()
    need = 256*8
    while len(pos) < need:
        x = (x*6364136223846793005 + 1442695040888963407) % (1<<64)
        p = (x >> 17) % n
        if p not in used:
            used.add(p); pos.append(p)
    def getbyte(i):
        v=0
        for b in range(8):
            v = (v<<1) | (frames[pos[i*8+b]*2] & 1)
        return v
    ln = getbyte(0)
    print(bytes(getbyte(i+1) for i in range(ln)).decode(), end='')
main()
