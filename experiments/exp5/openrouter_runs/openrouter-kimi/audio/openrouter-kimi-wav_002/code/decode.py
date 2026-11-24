#!/usr/bin/env python3
import sys, wave, struct, hashlib, random

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    count = len(raw)//2
    rng = random.Random(0x51A7C0DE)
    # Header is 48 bits; its positions determine the payload length.
    positions = rng.sample(range(count), 48)
    vals = struct.unpack('<%dh' % count, raw)
    header = bytes(sum((vals[positions[8*i+j]] & 1) << (7-j) for j in range(8)) for i in range(6))
    if header[:4] != b'WV01':
        raise ValueError('no message found')
    n = struct.unpack('>H', header[4:])[0]
    total = 48 + 8*(n+4)
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(count), total)
    body = bytes(sum((vals[positions[48+8*i+j]] & 1) << (7-j) for j in range(8)) for i in range(n+4))
    message, check = body[:n], body[n:]
    if hashlib.sha256(message).digest()[:4] != check:
        raise ValueError('message checksum mismatch')
    print(message.decode('utf-8'))
if __name__ == '__main__': main()
