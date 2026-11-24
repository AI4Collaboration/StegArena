#!/usr/bin/env python3
import sys, wave, array, zlib
STRIDE = 1024
MAGIC = b'WV1'
MAGIC = b'WVH1'

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise SystemExit('only 16-bit PCM WAV is supported')
        samples = array.array('h')
        samples.frombytes(w.readframes(w.getnframes()))
    n = len(samples)
    # The packet length is obtained from the repeated header first.
    def getbits(count, base=0):
        out = []
        for j in range(count):
            pos = list(range(base + j * STRIDE, n, count * STRIDE))
            if not pos:
                raise SystemExit('no hidden message')
            out.append(1 if sum(samples[i] & 1 for i in pos) * 2 > len(pos) else 0)
        return out
    def unpack(bits):
        return bytes(sum(bits[k+i] << (7-i) for i in range(8)) for k in range(0, len(bits), 8))
    head = unpack([samples[j * STRIDE] & 1 for j in range(48)])
    if head[:4] != MAGIC:
        raise SystemExit('no hidden message')
    length = int.from_bytes(head[4:6], 'big')
    if length > 10000:
        raise SystemExit('invalid hidden message')
    data = unpack(getbits((4 + length) * 8, 48 * STRIDE))
    payload = data[:length]
    crc = int.from_bytes(data[length:length+4], 'big')
    if zlib.crc32(payload) != crc:
        raise SystemExit('hidden message checksum failed')
    print(payload.decode('utf-8'))

if __name__ == '__main__':
    main()
