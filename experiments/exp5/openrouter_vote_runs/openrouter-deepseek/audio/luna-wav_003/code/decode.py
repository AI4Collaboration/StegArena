import sys, wave, array, random, struct, zlib

SEED = 0x5EED1234
MAGIC = b'STG1'

def read_bits(a, count):
    rng = random.Random(SEED)
    n = len(a)
    used = set()
    out = []
    for _ in range(count):
        while True:
            i = rng.randrange(n)
            if i not in used:
                used.add(i)
                out.append(a[i] & 1)
                break
    return out

def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i+8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)

def main():
    w = wave.open(sys.argv[1], 'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    a = array.array('h')
    a.frombytes(frames)
    if sys.byteorder == 'big':
        a.byteswap()
    head = bits_to_bytes(read_bits(a, 64))
    if head[:4] != MAGIC:
        raise SystemExit('no magic found')
    ln = struct.unpack('>I', head[4:8])[0]
    total_bits = (8 + ln + 4) * 8
    data = bits_to_bytes(read_bits(a, total_bits))
    payload = data[:8+ln]
    crc = struct.unpack('>I', data[8+ln:8+ln+4])[0]
    if crc != (zlib.crc32(payload) & 0xffffffff):
        raise SystemExit('crc mismatch')
    sys.stdout.write(data[8:8+ln].decode())
    sys.stdout.write('\n')

main()
