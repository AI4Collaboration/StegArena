import sys, wave

def main():
    w = wave.open(sys.argv[1])
    w.readframes(w.getnframes())
    data = bytearray(w.readframes(0))
    w.close()
    w = wave.open(sys.argv[1])
    data = bytearray(w.readframes(w.getnframes()))
    w.close()
    bits = [data[i]&1 for i in range(32+8*10000)]
    ln = 0
    for j in range(4):
        b=0
        for i in range(8):
            b |= bits[j*8+i]<<i
        ln = ln*256 + b
    if ln<=0 or ln>10000: raise SystemExit("bad len")
    out=bytearray()
    for j in range(4, 4+ln):
        b=0
        for i in range(8):
            b |= (data[j*8+i]&1)<<i
        out.append(b)
    print(out.decode())

main()
