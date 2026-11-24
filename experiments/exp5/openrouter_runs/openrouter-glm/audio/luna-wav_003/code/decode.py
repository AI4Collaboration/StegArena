import sys, wave, hashlib, random

KEY = b'qZ7#kT2$vM9p'

def keystream(n):
    ks = b''
    while len(ks) < n:
        ks += hashlib.sha256(KEY + len(ks).to_bytes(4,'big')).digest()
    return ks[:n]

def positions(total, n):
    r = random.Random(int.from_bytes(hashlib.sha256(KEY+b'pos').digest()[:8],'big'))
    return r.sample(range(total), n)

def main():
    f = sys.argv[1]
    w = wave.open(f,'rb'); frames = w.readframes(w.getnframes()); w.close()
    total = len(frames)//2
    pos = positions(total, 72*8)
    def bit(i):
        p = pos[i]
        v = frames[2*p] | (frames[2*p+1]<<8)
        return v & 1
    def readbytes(n, start=0):
        out = bytearray()
        for j in range(n):
            b = 0
            for k in range(8):
                b = (b<<1) | bit(start + j*8 + k)
            out.append(b)
        return bytes(out)
    enc = readbytes(72)
    ks = keystream(72)
    dec = bytes(a^b for a,b in zip(enc, ks))
    ln = int.from_bytes(dec[:2],'big')
    print(dec[2:2+ln].decode('utf-8'))

main()
