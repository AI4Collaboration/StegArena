import sys, wave, struct, random, zlib

SEED = 0x5EED1234
MAGIC = b'STG2'

def positions(nsamples, count):
    rng = random.Random(SEED)
    return rng.sample(range(nsamples), count)

def keystream(n):
    rng = random.Random(SEED ^ 0xABCDEF)
    return bytes(rng.getrandbits(8) for _ in range(n))

def main():
    w = wave.open(sys.argv[1], 'rb')
    n = w.getnframes()
    raw = w.readframes(n)
    w.close()
    nsamples = len(raw) // 2

    def read_bits(count):
        pos = positions(nsamples, count)
        out = bytearray()
        cur = 0
        for i, p in enumerate(pos):
            off = p * 2
            val = raw[off] | (raw[off+1] << 8)
            cur |= (val & 1) << (i % 8)
            if i % 8 == 7:
                out.append(cur)
                cur = 0
        return bytes(out)

    hdr = read_bits(8 * 8)
    if hdr[:4] != MAGIC:
        sys.exit('no magic')
    ln = struct.unpack('<I', hdr[4:8])[0]
    total = 8 + ln + 4
    blob = read_bits(total * 8)
    ct = blob[8:8+ln]
    crc = struct.unpack('<I', blob[8+ln:8+ln+4])[0]
    if crc != (zlib.crc32(blob[:8+ln]) & 0xffffffff):
        sys.exit('crc fail')
    ks = keystream(ln)
    pt = bytes(a ^ b for a, b in zip(ct, ks))
    sys.stdout.write(pt.decode('utf-8'))

if __name__ == '__main__':
    main()
