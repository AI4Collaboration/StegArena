import sys, wave, struct

def main():
    inp = sys.argv[1]
    w = wave.open(inp)
    frames = w.readframes(w.getnframes())
    w.close()
    data = bytearray(frames)
    n = len(data)//2
    # read 32 bits of header
    def readbits(count):
        step = n // count
        out=''
        for i in range(count):
            idx = i*step
            v = struct.unpack_from('<h', data, idx*2)[0]
            out += str(v & 1)
        return out
    hb = readbits(32)
    length = int(hb,2)
    total = 32 + length*8
    bits = readbits(total)
    payload = bytes(int(bits[32+i*8:40+i*8],2) for i in range(length))
    print(payload.decode())

main()
