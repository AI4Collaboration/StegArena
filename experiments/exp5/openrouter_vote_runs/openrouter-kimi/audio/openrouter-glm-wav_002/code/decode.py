#!/usr/bin/env python3
import sys, wave, struct, hashlib

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    count = len(raw)//2
    def getbits(n):
        return [(raw[2*(count//4+i*37)] & 1) for i in range(n)]
    n = 0
    for bit in getbits(16): n = (n << 1) | bit
    bits = getbits((2+n+4)*8)
    out = bytearray(sum(bits[k*8+j] << (7-j) for j in range(8)) for k in range(2+n+4))
    data = bytes(out[2:-4])
    if hashlib.sha256(data).digest()[:4] != out[-4:]:
        raise ValueError('invalid payload')
    sys.stdout.write(data.decode('utf-8'))

if __name__ == '__main__':
    main()
