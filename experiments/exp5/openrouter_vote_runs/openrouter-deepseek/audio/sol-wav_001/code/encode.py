import sys, wave, array, random, zlib

SEED = 0x5EED1234
REPEAT = 5

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    a = array.array('h')
    a.frombytes(w.readframes(n))
    w.close()

    N = len(a)

    # Step 1: whiten every LSB with a keyed keystream so any pre-existing
    # LSB payload is destroyed and the LSB plane looks like pure noise.
    rng = random.Random(SEED)
    for i in range(N):
        a[i] = (a[i] & ~1) | rng.getrandbits(1)

    # Step 2: embed our frame at keyed pseudo-random positions.
    payload = secret.encode('utf-8')
    frame = b'MS' + len(payload).to_bytes(2, 'big') + payload
    frame += (zlib.crc32(frame) & 0xffffffff).to_bytes(4, 'big')
    bits = []
    for byte in frame:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)

    for bit in bits:
        for _ in range(REPEAT):
            idx = rng.randrange(N)
            a[idx] = (a[idx] & ~1) | bit

    out = wave.open(outp, 'wb')
    out.setparams(params)
    out.writeframes(a.tobytes())
    out.close()

if __name__ == '__main__':
    main()
