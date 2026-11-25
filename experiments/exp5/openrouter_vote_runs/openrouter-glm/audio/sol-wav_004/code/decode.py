import sys, wave

def main():
    f = sys.argv[1]
    w = wave.open(f,'rb')
    data = w.readframes(w.getnframes())
    w.close()
    step = 37
    bits = [data[i*step*2] & 1 for i in range(32)]
    n = 0
    for i in range(4):
        v=0
        for k in range(8):
            v |= bits[i*8+k] << k
        n |= v << (8*i)
    bits = [data[i*step*2] & 1 for i in range(32, 32+8*n)]
    out = bytearray()
    for j in range(n):
        v=0
        for k in range(8):
            v |= bits[j*8+k] << k
        out.append(v)
    print(out.decode())

main()
