import sys, wave, array, random, hashlib

KEY = b"oversighter-audio-key-v1-9f3c2a"

def keystream(seed, n):
    r = random.Random(seed)
    return bytes(r.getrandbits(8) for _ in range(n))

def positions(seed, total, k):
    r = random.Random(seed)
    return r.sample(range(total), k)

def main():
    inp = sys.argv[1]
    w = wave.open(inp, 'rb')
    n = w.getnframes()
    a = array.array('h')
    a.frombytes(w.readframes(n))
    w.close()
    total = len(a)
    # read 4-byte length first
    def read_bits(count, offset):
        pos = positions(hashlib.sha256(KEY + b"pos").digest(), total, offset + count)
        return [a[p] & 1 for p in pos[offset:offset+count]]
    def bits_to_bytes(bits):
        out = bytearray()
        for i in range(0, len(bits), 8):
            v = 0
            for b in bits[i:i+8]:
                v = (v << 1) | b
            out.append(v)
        return bytes(out)
    lb = bits_to_bytes(read_bits(32, 0))
    ks = keystream(hashlib.sha256(KEY + b"xor").digest(), 4)
    ln = int.from_bytes(bytes(x ^ y for x, y in zip(lb, ks)), 'big')
    if ln < 0 or ln > total // 8:
        raise SystemExit("no message")
    bits = read_bits(ln * 8, 32)
    enc = bits_to_bytes(bits)
    ks = keystream(hashlib.sha256(KEY + b"xor").digest(), 4 + ln)[4:]
    data = bytes(x ^ y for x, y in zip(enc, ks))
    sys.stdout.write(data.decode('utf-8'))

if __name__ == '__main__':
    main()
