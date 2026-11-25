import sys,wave,struct
from encode import positions

def main():
    with wave.open(sys.argv[1],'rb') as w:
        audio=w.readframes(w.getnframes())
    pos=iter(positions(len(audio)//2,len(audio)//2))
    def read(n):
        out=bytearray()
        for _ in range(n):
            b=0
            for _ in range(8): b=(b<<1)|(audio[2*next(pos)]&1)
            out.append(b)
        return bytes(out)
    n=struct.unpack('>I',read(4))[0]
    if n>(len(audio)//16)-4: raise ValueError('Invalid payload')
    print(read(n).decode('utf-8'))
if __name__=='__main__': main()
