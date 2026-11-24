import sys, wave

def main():
    w = wave.open(sys.argv[1])
    data = w.readframes(w.getnframes())
    w.close()
    bits = [data[i]&1 for i in range(32)]
    n = 0
    for j in range(4):
        v=0
        for i in range(8):
            v |= bits[j*8+i]<<i
        n = (n<<8)|v
    bits = [data[i]&1 for i in range(32+n*8)]
    out = bytearray()
    for j in range(n):
        v=0
        for i in range(8):
            v |= bits[32+j*8+i]<<i
        out.append(v)
    print(out.decode())

main()
