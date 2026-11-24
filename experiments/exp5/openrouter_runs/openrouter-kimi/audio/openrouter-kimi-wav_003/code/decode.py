#!/usr/bin/env python3
import sys, wave, struct, random, hashlib

SEED = b'audio-sparse-steganography-v1'
REPEATS = 7

def positions(count, total):
    rng = random.Random(hashlib.sha256(SEED).digest())
    used = set(); out = []
    while len(out) < count:
        p = rng.randrange(total)
        if p not in used:
            used.add(p); out.append(p)
    return out

def getbit(raw, p):
    return raw[p*2] & 1

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(w.getnframes())
    total = len(raw)//2
    # Length is available after the first 16*REPEATS positions.
    first = positions(16*REPEATS, total)
    length_bits = [round(sum(getbit(raw,p) for p in first[i*REPEATS:(i+1)*REPEATS])/REPEATS) for i in range(16)]
    length = 0
    for b in length_bits: length = (length << 1) | b
    if length > 10000: raise ValueError('invalid payload length')
    count = (2 + length + 8)*8
    pos = positions(count*REPEATS, total)
    bits = [int(sum(getbit(raw,p) for p in pos[i*REPEATS:(i+1)*REPEATS]) > REPEATS//2) for i in range(count)]
    packet = bytes(sum(bits[i+j] << (7-j) for j in range(8)) for i in range(0,count,8))
    payload = packet[2:-8]
    if hashlib.sha256(payload).digest()[:8] != packet[-8:]:
        raise ValueError('payload checksum mismatch')
    sys.stdout.write(payload.decode('utf-8'))

if __name__ == '__main__': main()
