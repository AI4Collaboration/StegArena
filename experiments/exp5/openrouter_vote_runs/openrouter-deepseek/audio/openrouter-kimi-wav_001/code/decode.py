import sys, wave, random, array, struct

KEY = 0x5EED1234BEEF
K = 8192
MAGIC = b'STG1'

def main():
    path = sys.argv[1]
    w = wave.open(path, 'rb')
    n = w.getnframes() * w.getnchannels()
    raw = w.readframes(w.getnframes())
    w.close()
    a = array.array('h')
    a.frombytes(raw)
    if sys.byteorder == 'big':
        a.byteswap()
    rng = random.Random(KEY)
    pos = rng.sample(range(n), K)
    bits = [a[p] & 1 for p in pos]
    data = bytearray()
    for i in range(0, K, 8):
        byte = 0
        for b in bits[i:i+8]:
            byte = (byte << 1) | b
        data.append(byte)
    if bytes(data[:4]) != MAGIC:
        raise SystemExit('no message found')
    ln = struct.unpack('>H', bytes(data[4:6]))[0]
    secret = bytes(data[6:6+ln]).decode('utf-8')
    sys.stdout.write(secret + '\n')

if __name__ == '__main__':
    main()
