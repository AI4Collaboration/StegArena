import sys
from encode import data_range, positions

def main():
    b = open(sys.argv[1], 'rb').read()
    start, size = data_range(b)
    pp = positions(size//2)
    def readbyte():
        v = 0
        for _ in range(8): v = (v << 1) | (b[start + 2*next(pp)] & 1)
        return v
    n = (readbyte() << 8) | readbyte()
    if (n+2)*8 > size//2: raise ValueError('invalid length')
    print(bytes(readbyte() for _ in range(n)).decode('utf-8'))
if __name__ == '__main__': main()
