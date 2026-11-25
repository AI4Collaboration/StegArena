import sys, wave, random

MAXBITS = 4096

def main():
    w = wave.open(sys.argv[1])
    params = w.getparams()
    n = w.getnframes()
    frames = w.readframes(n)
    w.close()
    total = len(frames)//2
    rng = random.Random(0x5eed1234)
    positions = sorted(rng.sample(range(total), MAXBITS))
    bits = [frames[p*2] & 1 for p in positions]
    def bytes_of(bs):
        out = bytearray()
        for i in range(0, len(bs), 8):
            v = 0
            for b in bs[i:i+8]:
                v = (v<<1)|b
            out.append(v)
        return bytes(out)
    hdr = bytes_of(bits[:16])
    ln = int.from_bytes(hdr,'big')
    secret = bytes_of(bits[16:16+ln*8])
    print(secret.decode())

main()
