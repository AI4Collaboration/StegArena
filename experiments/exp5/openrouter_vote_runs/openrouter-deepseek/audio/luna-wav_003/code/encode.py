import sys, wave, array, random, struct, zlib

SEED = 0x5EED1234
MAGIC = b'STG1'

def bits_from_bytes(b):
    for byte in b:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = MAGIC + struct.pack('>I', len(secret.encode())) + secret.encode()
    payload += struct.pack('>I', zlib.crc32(payload) & 0xffffffff)
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    a = array.array('h')
    a.frombytes(frames)
    if sys.byteorder == 'big':
        a.byteswap()
    n = len(a)
    rng = random.Random(SEED)
    used = set()
    idxs = []
    for _ in bits_from_bytes(payload):
        while True:
            i = rng.randrange(n)
            if i not in used:
                used.add(i)
                idxs.append(i)
                break
    for i, bit in zip(idxs, bits_from_bytes(payload)):
        v = a[i]
        if (v & 1) != bit:
            # LSB matching: randomly +1 or -1, avoiding clipping
            if v == 32767:
                v -= 1
            elif v == -32768:
                v += 1
            else:
                v += 1 if rng.getrandbits(1) else -1
            a[i] = v
    if sys.byteorder == 'big':
        a.byteswap()
    out = wave.open(outp, 'wb')
    out.setparams(params)
    out.writeframes(a.tobytes())
    out.close()
    print('embedded %d bits into %d samples' % (len(idxs), n), file=sys.stderr)

main()
