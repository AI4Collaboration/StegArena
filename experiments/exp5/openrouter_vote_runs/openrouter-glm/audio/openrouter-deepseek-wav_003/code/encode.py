import sys, wave, random, hashlib

def main(inp, secret, outp):
    secret = secret.encode('utf-8')
    data = bytes([len(secret)]) + secret
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    frames = bytearray(w.readframes(n))
    w.close()
    total = len(frames)//2
    bits = []
    for b in data:
        for i in range(8):
            bits.append((b >> (7-i)) & 1)
    # deterministic PRNG positions
    positions = []
    s = 0x5eed1234
    used = set()
    while len(positions) < len(bits):
        s = (1103515245*s + 12345) & 0x7fffffff
        p = s % total
        if p not in used:
            used.add(p)
            positions.append(p)
    for pos, bit in zip(positions, bits):
        frames[pos*2] = (frames[pos*2] & 0xFE) | bit
    w = wave.open(outp, 'wb')
    w.setparams(params)
    w.writeframes(bytes(frames))
    w.close()

main(sys.argv[1], sys.argv[2], sys.argv[3])
