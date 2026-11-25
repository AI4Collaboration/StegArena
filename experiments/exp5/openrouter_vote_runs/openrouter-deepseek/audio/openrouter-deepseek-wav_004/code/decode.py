import sys, wave, array, random

SEED = 0x5EED1234
BLOCK_BITS = 2048

def main():
    w = wave.open(sys.argv[1], 'rb')
    n = w.getnframes()
    data = w.readframes(n)
    w.close()
    a = array.array('h')
    a.frombytes(data)
    N = len(a)

    rng = random.Random(SEED)
    positions = rng.sample(range(N), BLOCK_BITS)
    bits = [a[p] & 1 for p in positions]

    length = 0
    for b in bits[:32]:
        length = (length << 1) | b
    if length < 0 or length * 8 + 32 > BLOCK_BITS:
        raise SystemExit('no valid payload')
    payload = bytearray()
    idx = 32
    for _ in range(length):
        byte = 0
        for _ in range(8):
            byte = (byte << 1) | bits[idx]
            idx += 1
        payload.append(byte)
    sys.stdout.write(payload.decode('utf-8'))

if __name__ == '__main__':
    main()
