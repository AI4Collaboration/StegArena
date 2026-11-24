import sys, wave, hashlib

def main(f):
    key = hashlib.sha256(b'steg-key').digest()
    w = wave.open(f,'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    seed = int.from_bytes(key,'big')
    x = seed
    seen=set()
    def gen(count):
        nonlocal x
        while len(seen) < count:
            x = (x*6364136223846793005 + 1442695040888963407) % (1<<64)
            p = (x >> 16) % n
            seen.add(p)
    gen(32)
    positions = sorted(seen)
    bits = [frames[p*2] & 1 for p in positions]
    def getbits(count):
        nonlocal bits, positions
        if len(bits) < count:
            gen(count)
            positions = sorted(seen)
            bits = [frames[p*2] & 1 for p in positions]
        return bits[:count]
    def getbytes(nbits):
        b = getbits(nbits)
        out=b''
        for i in range(0,nbits,8):
            v=0
            for j in range(8):
                v=(v<<1)|b[i+j]
            out+=bytes([v])
        return out
    ln = int.from_bytes(getbytes(32),'big')
    data = getbytes(32+ln*8)[4:]
    print(data.decode('utf-8'))

if __name__=='__main__':
    main(sys.argv[1])
