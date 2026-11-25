#!/usr/bin/env python3
import sys, wave, array, random, struct, zlib

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2: raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(0x51A7C0DE)
    used = set()
    def getbit():
        while True:
            i = rng.randrange(len(samples))
            if i not in used and -32767 < samples[i] < 32767:
                used.add(i); return samples[i] & 1
    def read(n):
        out = bytearray()
        for _ in range(n):
            v = 0
            for _ in range(8): v = (v << 1) | getbit()
            out.append(v)
        return bytes(out)
    if read(4) != b'WV01': raise ValueError('no message found')
    n = struct.unpack('>H', read(2))[0]
    if n > 4096: raise ValueError('invalid message length')
    msg = read(n)
    crc = struct.unpack('>I', read(4))[0]
    if zlib.crc32(b'WV01' + struct.pack('>H', n) + msg) & 0xffffffff != crc:
        raise ValueError('message checksum failed')
    sys.stdout.write(msg.decode('utf-8'))
if __name__ == '__main__': main()
