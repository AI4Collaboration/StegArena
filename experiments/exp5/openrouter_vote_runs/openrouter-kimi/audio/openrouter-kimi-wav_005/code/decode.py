#!/usr/bin/env python3
import sys, wave, struct, random, hashlib, array

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2: raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h'); samples.frombytes(raw)
    nbits = (4 + 255 + 4)*8
    reps = 31
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(1024, len(samples)), nbits*reps)
    vals = []
    for i in range(nbits):
        votes = sum(samples[p]&1 for p in positions[i*reps:(i+1)*reps])
        vals.append(1 if votes*2 > reps else 0)
    payload = bytes(sum(vals[i+j] << (7-j) for j in range(8)) for i in range(0, nbits, 8))
    if payload[:3] != b'WV1': raise ValueError('no message found')
    n = payload[3]
    msg = payload[4:4+n]
    if hashlib.sha256(msg).digest()[:4] != payload[4+n:8+n]: raise ValueError('checksum mismatch')
    print(msg.decode('utf-8'))
if __name__ == '__main__': main()
