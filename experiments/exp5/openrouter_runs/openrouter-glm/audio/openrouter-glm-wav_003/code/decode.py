import sys, wave

def main():
    w = wave.open(sys.argv[1])
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    def getbit(i):
        return frames[i*2] & 1
    ln = 0
    for i in range(32):
        ln = (ln<<1) | getbit(i)
    total = (32+ln)*8
    stride = max(1, n // total)
    data = bytearray()
    for j in range(ln):
        b = 0
        for k in range(8):
            b = (b<<1) | getbit((32 + j*8 + k)*stride)
        data.append(b)
    print(data.decode('utf-8'))

main()
