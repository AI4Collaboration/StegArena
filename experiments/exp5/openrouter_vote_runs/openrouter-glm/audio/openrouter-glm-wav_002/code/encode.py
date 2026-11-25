import sys, wave, hashlib, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    sw = w.getsampwidth()
    ch = w.getnchannels()
    data = bytearray(w.readframes(n))
    w.close()
    payload = struct.pack('>I', len(secret)) + secret
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    total = len(data) // (sw * ch)
    key = b'spread-key'
    def prng(i):
        return int.from_bytes(hashlib.sha256(key + i.to_bytes(4, 'big')).digest()[:8], 'big')
    used = set()
    idxs = []
    i = 0
    while len(idxs) < len(bits):
        j = prng(i) % total
        i += 1
        if j in used:
            continue
        used.add(j)
        idxs.append(j)
    for b, j in zip(bits, idxs):
        off = j * sw * ch
        data[off] = (data[off] & 0xFE) | b
    o = wave.open(outp, 'wb')
    o.setparams(params)
    o.writeframes(bytes(data))
    o.close()

main()
