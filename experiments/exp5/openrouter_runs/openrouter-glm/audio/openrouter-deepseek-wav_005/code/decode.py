import sys, wave

def main():
    w = wave.open(sys.argv[1])
    frames = w.readframes(w.getnframes())
    w.close()
    def bit(i):
        return frames[i*2] & 1
    magic = bytes(bit(i) for i in range(40))
    # rebuild bytes
    def readbytes(start, count):
        out = bytearray()
        for j in range(count):
            v = 0
            for k in range(8):
                v = (v<<1) | bit(start + j*8 + k)
            out.append(v)
        return bytes(out)
    m = readbytes(0,5)
    if m != b'STEG1':
        print('no data', file=sys.stderr); sys.exit(1)
    ln = int.from_bytes(readbytes(40,4),'big')
    print(readbytes(72, ln).decode('utf-8'))

main()
