import sys, wave, struct

def main():
    w = wave.open(sys.argv[1])
    n, ch, fr = w.getnframes(), w.getnchannels(), w.getframerate()
    frames = w.readframes(n)
    w.close()
    delay = 220; seg = 4410
    nsegs = n // seg
    def autocorr(s):
        num = 0; den = 0
        for j in range(s+delay, s+seg):
            for c in range(ch):
                v = struct.unpack_from('<h', frames, (j*ch+c)*2)[0]
                e0 = struct.unpack_from('<h', frames, ((j-delay)*ch+c)*2)[0]
                num += v*e0; den += e0*e0
        return num/den if den else 0
    vals = [autocorr(i*seg) for i in range(nsegs)]
    # threshold: cluster
    lo, hi = min(vals), max(vals)
    thr = (lo+hi)/2
    bits = ''.join('1' if v > thr else '0' for v in vals)
    ln = int(bits[:16], 2)
    payload = bits[16:16+ln*8]
    out = bytes(int(payload[i:i+8],2) for i in range(0,len(payload),8))
    print(out.decode('utf-8'))
main()
