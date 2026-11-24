import sys, wave, struct, random

KEY = 0x9e3779b9

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    payload = len(secret).to_bytes(4,'big') + secret
    bits = ''.join(f'{b:08b}' for b in payload)
    n = len(frames)//2
    rng = random.Random(KEY)
    # generate distinct positions via shuffle of a large index range
    positions = []
    seen = set()
    while len(positions) < len(bits):
        p = rng.randrange(n)
        if p not in seen:
            seen.add(p); positions.append(p)
    for p, b in zip(positions, bits):
        v = struct.unpack_from('<h', frames, 2*p)[0]
        v = (v & ~1) | int(b)
        struct.pack_into('<h', frames, 2*p, v)
    o = wave.open(out, 'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()

main()
