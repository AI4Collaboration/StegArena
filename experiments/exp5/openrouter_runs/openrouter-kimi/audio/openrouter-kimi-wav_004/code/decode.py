#!/usr/bin/env python3
import sys, wave, struct, random

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(w.getnframes())
    count = len(raw)//2
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(count), 48)
    def getbits(pos):
        return [((raw[p*2] | (raw[p*2+1] << 8)) & 1) for p in pos]
    def tobytes(bits):
        return bytes(sum(bits[i+j] << (7-j) for j in range(8)) for i in range(0,len(bits),8))
    header = tobytes(getbits(positions))
    if header[:4] != b'WV01':
        raise ValueError('no embedded message')
    size = struct.unpack('>H', header[4:6])[0]
    positions += rng.sample([],0)  # keep the generator use explicit
    # random.sample consumed the full state for the first draw; reproduce the
    # encoder's single draw now that the payload length is known.
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(count), 48 + size*8)
    message = tobytes(getbits(positions))[6:]
    sys.stdout.write(message.decode('utf-8'))

if __name__ == '__main__':
    main()
