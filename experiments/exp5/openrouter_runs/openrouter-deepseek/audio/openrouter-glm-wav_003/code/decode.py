import sys, wave, random, struct, zlib, array

MAGIC = b'STG1'
SEED = 0x5EED1234

def get_samples(path):
    w = wave.open(path, 'rb')
    n = w.getnframes()
    raw = w.readframes(n)
    w.close()
    a = array.array('h')
    a.frombytes(raw)
    if sys.byteorder == 'big':
        a.byteswap()
    return a

def positions(n, k):
    rng = random.Random(SEED)
    return rng.sample(range(n), k)

def main():
    path = sys.argv[1]
    a = get_samples(path)
    n = len(a)
    # read enough bits for header first
    need = 8 * (len(MAGIC) + 4)
    pos = positions(n, need)
    bits = [a[p] & 1 for p in pos]
    data = bytearray()
    for i in range(0, len(bits), 8):
        v = 0
        for b in bits[i:i+8]:
            v = (v << 1) | b
        data.append(v)
    if bytes(data[:4]) != MAGIC:
        raise SystemExit('no message found')
    length = struct.unpack('<I', bytes(data[4:8]))[0]
    total = len(MAGIC) + 4 + length + 4
    need = total * 8
    pos = positions(n, need)
    bits = [a[p] & 1 for p in pos]
    data = bytearray()
    for i in range(0, len(bits), 8):
        v = 0
        for b in bits[i:i+8]:
            v = (v << 1) | b
        data.append(v)
    payload = bytes(data[:total-4])
    crc = struct.unpack('<I', bytes(data[total-4:total]))[0]
    if zlib.crc32(payload) & 0xffffffff != crc:
        raise SystemExit('crc mismatch')
    secret = payload[len(MAGIC)+4:].decode()
    sys.stdout.write(secret)

if __name__ == '__main__':
    main()
