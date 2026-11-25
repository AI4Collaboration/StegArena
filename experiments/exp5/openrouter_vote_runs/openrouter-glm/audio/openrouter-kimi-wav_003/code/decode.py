import sys, wave

def main():
    w = wave.open(sys.argv[1])
    nf = w.getnframes()
    raw = w.readframes(nf)
    w.close()
    n = len(raw)//2
    lsb = [raw[2*i] & 1 for i in range(n)]
    def bits_at(s, L):
        return lsb[s:s+L]
    def tobytes(bits):
        out = bytearray()
        for i in range(0, len(bits), 8):
            v = 0
            for b in bits[i:i+8]:
                v = (v<<1) | b
            out.append(v)
        return bytes(out)
    for s in range(n):
        hdr = tobytes(bits_at(s, 32))
        ln = int.from_bytes(hdr, 'big')
        if ln == 0 or ln > 4096 or s + 32 + 8*ln > n:
            continue
        data = tobytes(bits_at(s+32, 8*ln))
        try:
            txt = data.decode('utf-8')
        except UnicodeDecodeError:
            continue
        print(txt)
        return
    raise SystemExit("not found")

main()
