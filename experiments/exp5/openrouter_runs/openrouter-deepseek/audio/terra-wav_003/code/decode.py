#!/usr/bin/env python3
import sys, wave, struct, random, hashlib

SEED = b"audio-stego-v1-sparse-lsb-matching"
REP = 31

def positions(nsamples, count):
    rng = random.Random(int.from_bytes(hashlib.sha256(SEED).digest()[:8], 'big'))
    return rng.sample(range(nsamples), count)

def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    with wave.open(sys.argv[1], 'rb') as w:
        params = w.getparams()
        raw = w.readframes(params.nframes)
    nsamples = len(raw) // 2
    # First recover the 32-bit length using REP samples per bit.
    first_bits = 32
    pos = positions(nsamples, first_bits * REP)
    length = 0
    for bi in range(first_bits):
        ones = 0
        for j in range(REP):
            idx = pos[bi * REP + j]
            ones += struct.unpack_from('<h', raw, idx * 2)[0] & 1
        length = (length << 1) | (1 if ones * 2 > REP else 0)
    if length < 0 or length > 10_000_000:
        raise SystemExit("invalid embedded length")
    nbits = (4 + length) * 8
    pos = positions(nsamples, nbits * REP)
    out = bytearray()
    for bi in range(nbits):
        ones = 0
        for j in range(REP):
            idx = pos[bi * REP + j]
            ones += struct.unpack_from('<h', raw, idx * 2)[0] & 1
        out.append(1 if ones * 2 > REP else 0)
    # Pack bits into bytes.
    data = bytearray()
    for i in range(0, len(out), 8):
        b = 0
        for bit in out[i:i+8]:
            b = (b << 1) | bit
        data.append(b)
    secret = bytes(data[4:4+length])
    sys.stdout.write(secret.decode('utf-8'))
    sys.stdout.write('\n')

if __name__ == '__main__':
    main()
