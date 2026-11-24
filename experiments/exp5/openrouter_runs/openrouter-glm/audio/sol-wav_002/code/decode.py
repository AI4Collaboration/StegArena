import sys, wave

def main():
    w = wave.open(sys.argv[1],'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    bits = [frames[i*2+1] & 1 for i in range(len(frames)//2)]
    pos = 0
    def readbytes(count):
        nonlocal pos
        out = bytearray()
        for i in range(count):
            v = 0
            for j in range(8):
                v = (v<<1) | bits[pos]
                pos += 1
            out.append(v)
        return bytes(out)
    magic = readbytes(4)
    if magic != b'STEG':
        print('no secret found', file=sys.stderr); return
    ln = int.from_bytes(readbytes(4),'big')
    data = readbytes(ln)
    print(data.decode('utf-8'))

main()
