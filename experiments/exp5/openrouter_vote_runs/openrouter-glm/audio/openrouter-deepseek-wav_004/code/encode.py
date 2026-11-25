import sys, wave, struct, hashlib

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    data = bytearray(w.readframes(n))
    w.close()
    payload = secret.encode()
    # header: 4-byte length + payload
    msg = len(payload).to_bytes(4,'big') + payload
    bits = ''.join(f'{b:08b}' for b in msg)
    total = len(data)//2
    # pseudo-random positions via hash chain
    pos = 0
    seed = 123456789
    used = set()
    for bit in bits:
        while True:
            seed = (seed*1103515245 + 12345) & 0x7fffffff
            pos = seed % total
            if pos not in used:
                used.add(pos); break
        b = int(bit)
        data[2*pos] = (data[2*pos] & 0xFE) | b
    o = wave.open(out,'wb')
    o.setparams(params)
    o.writeframes(bytes(data))
    o.close()
main()
