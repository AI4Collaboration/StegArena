import sys, wave, struct

def main():
    w = wave.open(sys.argv[1])
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    # read length first: 32 bits
    def readbits(count, starti):
        stride = max(1,(n-1)//count)
        out=''
        for i in range(starti, starti+count):
            pos = (i*stride)%n
            v = struct.unpack_from('<h', frames, pos*2)[0]
            out += str(v & 1)
        return out
    lb = readbits(32, 0)
    ln = int(lb,2)
    total = 32 + ln*8
    stride = max(1,(n-1)//total)
    bits=''
    for i in range(total):
        pos=(i*stride)%n
        v=struct.unpack_from('<h',frames,pos*2)[0]
        bits+=str(v&1)
    data = bytes(int(bits[i:i+8],2) for i in range(32,32+ln*8))
    print(data.decode())

main()
