import sys, wave, array, random, hashlib, struct

KEY = b"oversighter-stego-key-v1"

def prng_positions(n_samples, count, key):
    seed = int.from_bytes(hashlib.sha256(key).digest()[:8], 'big')
    rng = random.Random(seed)
    return rng.sample(range(n_samples), count)

def main():
    w = wave.open(sys.argv[1], 'rb')
    n = w.getnframes()
    raw = w.readframes(n)
    w.close()
    a = array.array('h')
    a.frombytes(raw)
    if sys.byteorder != 'little':
        a.byteswap()
    # read length first: need positions for 4 bytes = 32 bits
    pos32 = prng_positions(len(a), 32, KEY)
    length = 0
    for p in pos32:
        length = (length << 1) | (a[p] & 1)
    if length <= 0 or length > 100000:
        raise SystemExit("bad length")
    total_bits = (4 + length + 8) * 8
    positions = prng_positions(len(a), total_bits, KEY)
    bits = [a[p] & 1 for p in positions]
    payload = bytearray()
    for i in range(0, total_bits, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i+j]
        payload.append(b)
    body = bytes(payload[:4+length])
    chk = bytes(payload[4+length:4+length+8])
    if hashlib.sha256(body).digest()[:8] != chk:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(body[4:].decode('utf-8'))

if __name__ == '__main__':
    main()
