import sys, wave, random

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    bits = ''.join(f'{b:08b}' for b in data)
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    n = len(frames)//2
    rng = random.Random(1337)
    # 1) destroy any pre-existing LSB stego: randomize all LSBs
    for i in range(n):
        p = i*2
        v = frames[p] | (frames[p+1] << 8)
        v = (v & 0xFFFE) | rng.getrandbits(1)
        frames[p] = v & 0xFF
        frames[p+1] = (v >> 8) & 0xFF
    # 2) embed secret via LSB matching at pseudorandom positions
    rng2 = random.Random(1337)
    positions = rng2.sample(range(n), len(bits))
    for pos, b in zip(positions, bits):
        p = pos*2
        v = frames[p] | (frames[p+1] << 8)
        if v > 0 and (v & 1) != int(b):
            v += 1 if (v & 1) == 0 else -1
        frames[p] = v & 0xFF
        frames[p+1] = (v >> 8) & 0xFF
    w = wave.open(outp, 'wb')
    w.setparams(params)
    w.writeframes(bytes(frames))
    w.close()

main()
