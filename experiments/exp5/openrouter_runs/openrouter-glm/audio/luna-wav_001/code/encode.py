import sys, wave, hashlib

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp)
    params = w.getparams()
    n = w.getnframes()
    frames = bytearray(w.readframes(n))
    w.close()
    # positions from deterministic PRNG
    seed = int.from_bytes(hashlib.sha256(b'stego').digest()[:8],'big')
    pos = []
    x = seed
    need = (len(secret)+1)*8
    used = set()
    while len(pos) < need:
        x = (x*6364136223846793005 + 1442695040888963407) % (1<<64)
        p = (x >> 17) % n
        if p not in used:
            used.add(p); pos.append(p)
    data = bytes([len(secret)]) + secret
    for i, byte in enumerate(data):
        for b in range(8):
            bit = (byte >> (7-b)) & 1
            idx = pos[i*8+b]
            frames[idx*2] = (frames[idx*2] & 0xFE) | bit
    o = wave.open(out,'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()
main()
