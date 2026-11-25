import sys, wave
from encode import positions

def main():
    with wave.open(sys.argv[1], 'rb') as f:
        raw = f.readframes(f.getnframes())
    pos = positions(raw, 65537*8)
    def readbyte():
        v = 0
        for _ in range(8): v = (v << 1) | (raw[next(pos)] & 1)
        return v
    size = (readbyte() << 8) | readbyte()
    data = bytes(readbyte() for _ in range(size))
    print(data.decode('utf-8'))
if __name__ == '__main__': main()
