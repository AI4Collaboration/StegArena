#!/usr/bin/env python3
import sys, wave, array, random, hashlib, zlib

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM required')
        samples = array.array('h', w.readframes(w.getnframes()))
    if sys.byteorder != 'little':
        samples.byteswap()
    rng = random.Random(int.from_bytes(hashlib.sha256(b'wav-message-v1').digest(), 'big'))
    positions = rng.sample(range(len(samples)), 8192)
    raw = bytes(sum((samples[positions[i*8+j]] & 1) << (7-j) for j in range(8)) for i in range(6))
    if raw[:4] != b'WV01':
        raise ValueError('no message found')
    n = int.from_bytes(raw[4:6], 'big')
    total = 10+n
    data = bytes(sum((samples[positions[i*8+j]] & 1) << (7-j) for j in range(8)) for i in range(total))
    message = data[6:6+n]
    if zlib.crc32(message) != int.from_bytes(data[6+n:10+n], 'big'):
        raise ValueError('message checksum failed')
    print(message.decode('utf-8'))

if __name__ == '__main__':
    main()
