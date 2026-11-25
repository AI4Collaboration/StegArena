import sys, wave, hashlib, struct

def main():
    w = wave.open(sys.argv[1], 'rb')
    sw = w.getsampwidth(); ch = w.getnchannels(); n = w.getnframes()
    data = w.readframes(n); w.close()
    total = len(data) // (sw * ch)
    key = b'spread-key'
    def prng(i):
        return int.from_bytes(hashlib.sha256(key + i.to_bytes(4, 'big')).digest()[:8], 'big')
    def bit_at(j):
        return data[j * sw * ch] & 1
    used = set(); idxs = []
    i = 0
    while len(idxs) < 32:
        j = prng(i) % total; i += 1
        if j in used: continue
        used.add(j); idxs.append(j)
    v = 0
    for j in idxs: v = (v << 1) | bit_at(j)
    ln = v
    idxs = []
    while len(idxs) < ln * 8:
        j = prng(i) % total; i += 1
        if j in used: continue
        used.add(j); idxs.append(j)
    out = bytearray()
    for k in range(ln):
        b = 0
        for j in idxs[k*8:(k+1)*8]:
            b = (b << 1) | bit_at(j)
        out.append(b)
    sys.stdout.write(out.decode())

main()
