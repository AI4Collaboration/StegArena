import sys, wave, struct, zlib, random

MAGIC = b'STG1'
SEED = 0x5EED1234
REP = 1

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = MAGIC + struct.pack('<I', len(secret.encode())) + secret.encode()
    payload += struct.pack('<I', zlib.crc32(payload) & 0xffffffff)
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    coded = []
    for b in bits:
        coded.extend([b] * REP)
    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    samples = list(struct.unpack('<%dh' % (len(frames)//2), frames))
    n = len(samples)
    need = len(coded)
    if need > n:
        raise SystemExit('file too small')
    rng = random.Random(SEED)
    positions = rng.sample(range(n), need)
    for pos, bit in zip(positions, coded):
        v = samples[pos]
        samples[pos] = (v & ~1) | bit
    out = struct.pack('<%dh' % n, *samples)
    with wave.open(outp, 'wb') as w:
        w.setparams(params)
        w.writeframes(out)

if __name__ == '__main__':
    main()
