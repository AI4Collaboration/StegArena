#!/usr/bin/env python3
import sys, wave, array, random, hashlib
SEED = 0x51A7C0DE

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    counts = [0] * 32768
    for sample in samples:
        counts[(sample & 0xffff) >> 1] += 1
    eligible = [g for g, n in enumerate(counts) if n >= 2]
    random.Random(SEED).shuffle(eligible)
    # The fixed header is 48 bits, so its length is known before the body.
    def extract(nbits):
        selected = {g: i for i, g in enumerate(eligible[:nbits])}
        seen = [0] * 32768
        values = [None] * nbits
        for sample in samples:
            group = (sample & 0xffff) >> 1
            rank = seen[group]
            seen[group] = rank + 1
            if rank < 2 and group in selected:
                i = selected[group]
                baseline = (rank + group) & 1
                values[i] = (sample & 1) ^ baseline
        return values
    def pack(bits):
        return bytes(sum(bits[j+i] << (7-i) for i in range(8)) for j in range(0, len(bits), 8))
    header = pack(extract(48))
    if header[:4] != b'WV02':
        raise ValueError('no embedded message')
    size = int.from_bytes(header[4:6], 'big')
    payload = pack(extract(48 + 8 * (size + 16)))
    message = payload[6:6+size]
    if payload[6+size:6+size+16] != hashlib.sha256(message).digest()[:16]:
        raise ValueError('embedded message failed integrity check')
    sys.stdout.write(message.decode('utf-8'))

if __name__ == '__main__':
    main()
