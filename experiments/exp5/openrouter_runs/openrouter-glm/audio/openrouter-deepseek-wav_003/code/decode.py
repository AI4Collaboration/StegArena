import sys, wave, random

def main():
    w = wave.open(sys.argv[1])
    p = w.getparams()
    n = w.getnframes()
    frames = w.readframes(n)
    w.close()
    step = p.sampwidth*p.nchannels
    rng = random.Random(1337)
    positions = rng.sample(range(n), (4+256)*8)
    bits = [frames[q*step] & 1 for q in positions]
    def tobytes(bs):
        out=bytearray()
        for i in range(0,len(bs),8):
            v=0
            for b in bs[i:i+8]: v=(v<<1)|b
            out.append(v)
        return bytes(out)
    ln = int.from_bytes(tobytes(bits[:32]),'big')
    print(tobytes(bits[32:32+ln*8]).decode('utf-8','replace'), end='')

main()
