import sys, wave, struct

def main():
    w = wave.open(sys.argv[1])
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    samples = struct.unpack('<%dh'%n, frames)
    def getbit(i): return samples[i]&1
    def getbyte(i):
        v=0
        for k in range(8):
            v |= getbit(i*8+k)<<k
        return v
    ln = int.from_bytes(bytes(getbyte(i) for i in range(4)),'big')
    data = bytes(getbyte(i) for i in range(4,4+ln))
    print(data.decode())
main()
