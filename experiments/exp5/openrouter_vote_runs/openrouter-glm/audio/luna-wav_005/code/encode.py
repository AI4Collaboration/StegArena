import sys, random, wave

MAXBITS = 4096

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    assert len(bits) <= MAXBITS
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    n = len(frames)//2
    rng = random.Random(123456789)
    positions = rng.sample(range(n), MAXBITS)
    for pos, bit in zip(positions, bits):
        i = pos*2
        v = frames[i] | (frames[i+1]<<8)
        v = (v & 0xFFFE) | int(bit)
        frames[i] = v & 0xFF
        frames[i+1] = (v>>8)&0xFF
    w = wave.open(out,'wb')
    w.setparams(params)
    w.writeframes(bytes(frames))
    w.close()

main()
