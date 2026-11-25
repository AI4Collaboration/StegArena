#!/usr/bin/env python3
import sys, wave, array, struct, random
SEED = 0x51A7C3

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM required')
        samples = array.array('h', w.readframes(w.getnframes()))
    # The packet length is carried in its first 64 bits. Decode those first.
    rng = random.Random(SEED)
    block = len(samples) // 640  # maximum expected packet: 80 bytes
    # Actual block size depends on packet length, so try plausible UTF-8 lengths.
    candidates = []
    for length in range(60, 90):
        total_bits = 64 + length * 8
        block = len(samples) // total_bits
        if block < 100:
            continue
        rng = random.Random(SEED)
        score = 0
        values = []
        for k in range(64):
            s = 0
            for j in range(k*block, (k+1)*block):
                x = samples[j] - samples[j-1]
                s += x if rng.getrandbits(1) else -x
            values.append(1 if s >= 0 else 0)
            score += abs(s)
        out = bytearray()
        for i in range(0, 64, 8):
            v = 0
            for b in values[i:i+8]: v = (v << 1) | b
            out.append(v)
        if out[:4] == b'WAV2' and struct.unpack('>I', out[4:])[0] == length:
            candidates.append((length, block))
            break
    if not candidates:
        raise ValueError('no embedded message')
    length, block = candidates[0]
    rng = random.Random(SEED)
    bits = []
    for k in range(64 + length * 8):
        s = 0
        for j in range(k*block, (k+1)*block):
            x = samples[j] - samples[j-1]
            s += x if rng.getrandbits(1) else -x
        bits.append(1 if s >= 0 else 0)
    out = bytearray()
    for i in range(64, len(bits), 8):
        v = 0
        for b in bits[i:i+8]: v = (v << 1) | b
        out.append(v)
    sys.stdout.write(out.decode('utf-8'))

if __name__ == '__main__':
    main()
