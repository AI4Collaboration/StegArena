#!/usr/bin/env python3
import sys, wave, struct, hashlib

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(w.getnframes())
    samples = struct.unpack('<%dh' % (len(raw)//2), raw)
    stride, offset = 12000, 173
    def read(n, start=0):
        out = bytearray()
        for i in range(n):
            v = 0
            for j in range(8):
                pos = offset + stride*(start+i*8+j)
                v = (v << 1) | (samples[pos] & 1)
            out.append(v)
        return bytes(out)
    if read(4) != b'WV01':
        raise ValueError('no message found')
    n = struct.unpack('>H', read(2, 32))[0]
    data = read(n, 48)
    check = read(4, 48+n*8)
    if hashlib.sha256(data).digest()[:4] != check:
        raise ValueError('message checksum mismatch')
    sys.stdout.write(data.decode('utf-8'))
if __name__ == '__main__': main()
