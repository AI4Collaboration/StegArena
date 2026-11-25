import sys, wave

def main():
    w = wave.open(sys.argv[1],'rb')
    sw = w.getsampwidth()
    frames = w.readframes(w.getnframes())
    w.close()
    total_samples = len(frames)//sw
    bits=[]
    # read first 32 bits to get length
    def read(n, start):
        out=0
        for i in range(n):
            s=(start+i)
            off=s*sw
            out=(out<<1)|(frames[off]&1)
        return out
    ln = read(32,0)
    data = read(ln*8, 32)
    print(data.to_bytes(ln,'big').decode())

main()
