import sys, wave, struct, random, zlib

SEED = 0x5EED1234
CLEAN_SEED = 0xC1EA4
MAGIC = b'STG2'
CLEAN_SAMPLES = 300000

def positions(nsamples, count):
    rng = random.Random(SEED)
    return rng.sample(range(nsamples), count)

def keystream(n):
    rng = random.Random(SEED ^ 0xABCDEF)
    return bytes(rng.getrandbits(8) for _ in range(n))

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    raw = bytearray(w.readframes(n))
    w.close()
    nsamples = len(raw) // 2

    # 1) Scrub any pre-existing LSB payload near the start of the stream.
    crng = random.Random(CLEAN_SEED)
    for p in range(min(CLEAN_SAMPLES, nsamples)):
        off = p * 2
        val = raw[off] | (raw[off+1] << 8)
        val = (val & ~1) | crng.getrandbits(1)
        raw[off] = val & 0xff
        raw[off+1] = (val >> 8) & 0xff

    # 2) Build encrypted payload.
    payload = secret.encode('utf-8')
    ks = keystream(len(payload))
    ct = bytes(a ^ b for a, b in zip(payload, ks))
    blob = MAGIC + struct.pack('<I', len(ct)) + ct
    blob += struct.pack('<I', zlib.crc32(blob) & 0xffffffff)

    bits = []
    for byte in blob:
        for i in range(8):
            bits.append((byte >> i) & 1)

    pos = positions(nsamples, len(bits))
    for p, b in zip(pos, bits):
        off = p * 2
        val = raw[off] | (raw[off+1] << 8)
        val = (val & ~1) | b
        raw[off] = val & 0xff
        raw[off+1] = (val >> 8) & 0xff

    with wave.open(outp, 'wb') as o:
        o.setparams(params)
        o.writeframes(bytes(raw))

if __name__ == '__main__':
    main()
