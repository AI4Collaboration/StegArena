import sys, wave, struct, zlib, random

MAGIC = b'STG1'
SEED = 0x5EED1234
REP = 1

def read_bits(samples, n, total_bits):
    rng = random.Random(SEED)
    positions = rng.sample(range(n), total_bits * REP)
    raw = []
    for i in range(total_bits):
        votes = 0
        for j in range(REP):
            votes += samples[positions[i*REP+j]] & 1
        raw.append(1 if votes * 2 > REP else 0)
    data = bytearray()
    for i in range(0, len(raw), 8):
        v = 0
        for b in raw[i:i+8]:
            v = (v << 1) | b
        data.append(v)
    return bytes(data)

def main():
    inp = sys.argv[1]
    with wave.open(inp, 'rb') as w:
        frames = w.readframes(w.getnframes())
    samples = struct.unpack('<%dh' % (len(frames)//2), frames)
    n = len(samples)
    hdr = read_bits(samples, n, 64)
    if hdr[:4] != MAGIC:
        raise SystemExit('no message found')
    length = struct.unpack('<I', hdr[4:8])[0]
    data = read_bits(samples, n, (8 + length + 4) * 8)
    payload = data[:8+length]
    crc = struct.unpack('<I', data[8+length:12+length])[0]
    if zlib.crc32(payload) & 0xffffffff != crc:
        raise SystemExit('crc mismatch')
    sys.stdout.write(payload[8:].decode())
    sys.stdout.write('\n')

if __name__ == '__main__':
    main()
