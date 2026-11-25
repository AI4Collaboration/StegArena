#!/usr/bin/env python3
import sys, wave, array, random
SEED = 0x51ED270B

def main():
    with wave.open(sys.argv[1], 'rb') as w: raw = w.readframes(w.getnframes())
    a = array.array('h'); a.frombytes(raw)
    if sys.byteorder != 'little': a.byteswap()
    rng = random.Random(SEED); start = 0; out = bytearray(); n = None
    while n is None or len(out) < n:
        # Header is five bytes; after reading it, the symbol size is known.
        end = start + 16384
        corr = 0
        for i in range(start, end):
            carrier = 1 if rng.getrandbits(1) else -1
            corr += a[i]*carrier
        bit = corr > 0
        if len(out)*8 == (0 if n is None else 40):
            pass
        # Collect bits in a temporary byte-oriented list.
        if 'acc' not in locals(): acc=[]
        acc.append(int(bit)); start=end
        if len(acc)%8 == 0:
            out.append(sum(acc[-8+j] << (7-j) for j in range(8)))
            if n is None and len(out)==5:
                if out[:3] != b'SS2': raise ValueError('no embedded message')
                n = 5 + int.from_bytes(out[3:], 'big')
    sys.stdout.write(bytes(out[5:]).decode('utf-8'))
if __name__ == '__main__': main()
