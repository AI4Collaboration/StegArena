#!/usr/bin/env python3
import sys, wave, array, random, hashlib
SEED = 0x51A7C0DE

def payload_for(secret):
    data = secret.encode('utf-8')
    if len(data) > 65535:
        raise ValueError('secret too long')
    payload = b'WV02' + len(data).to_bytes(2, 'big') + data + hashlib.sha256(data).digest()[:16]
    return [(byte >> (7 - (i & 7))) & 1 for byte in payload for i in range(8)]

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    bits = payload_for(secret)
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise ValueError('16-bit PCM required')
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    counts = [0] * 32768
    for sample in samples:
        counts[(sample & 0xffff) >> 1] += 1
    eligible = [g for g, n in enumerate(counts) if n >= 2]
    random.Random(SEED).shuffle(eligible)
    if len(bits) > len(eligible):
        raise ValueError('audio too short')
    selected = {g: i for i, g in enumerate(eligible[:len(bits)])}
    seen = [0] * 32768
    for pos, sample in enumerate(samples):
        group = (sample & 0xffff) >> 1
        rank = seen[group]
        seen[group] = rank + 1
        bit = (rank + group) & 1
        if rank < 2 and group in selected:
            bit ^= bits[selected[group]]
        samples[pos] = (sample & ~1) | bit
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == '__main__':
    main()
