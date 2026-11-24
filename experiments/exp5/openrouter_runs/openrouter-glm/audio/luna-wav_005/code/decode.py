import sys, wave
from keystream import keystream

def main():
    w = wave.open(sys.argv[1],'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    nsamples = len(frames)//2
    ks = keystream(nsamples)
    def getbit(i):
        return ((frames[i*2]&1) ^ ((ks[i>>3]>>(i&7))&1))
    n=0
    for i in range(32):
        n=(n<<1)|getbit(i)
    data=bytearray()
    for j in range(n):
        b=0
        for i in range(8):
            b=(b<<1)|getbit(32+j*8+i)
        data.append(b)
    print(data.decode())

main()
