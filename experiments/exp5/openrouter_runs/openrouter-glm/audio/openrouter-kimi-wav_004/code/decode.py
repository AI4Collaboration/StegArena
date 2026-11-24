import sys, wave, hashlib

def main():
    f = sys.argv[1]
    w = wave.open(f)
    frames = w.readframes(w.getnframes())
    w.close()
    # read bits until we have header+length
    def readbytes(n, start):
        bs = []
        for i in range(start, start+n*8, 8):
            byte = 0
            for j in range(8):
                byte = (byte<<1) | (frames[i+j] & 1)
            bs.append(byte)
        return bytes(bs), start+n*8
    magic, p = readbytes(5, 0)
    assert magic == b'STEG1', 'no magic'
    ln, p = readbytes(4, p)
    n = int.from_bytes(ln, 'big')
    data, p = readbytes(n, p)
    chk, p = readbytes(32, p)
    assert hashlib.sha256(data).digest() == chk, 'checksum fail'
    print(data.decode())
main()
