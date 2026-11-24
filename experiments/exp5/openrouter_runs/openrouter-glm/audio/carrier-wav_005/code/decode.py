import sys, wave, random, hashlib

MAXBITS = 4096

def main():
    f = sys.argv[1]
    w = wave.open(f, 'rb')
    params = w.getparams()
    n = params.nframes * params.nchannels
    data = w.readframes(params.nframes)
    w.close()
    seed = int(hashlib.sha256(b'stego-key-v1').hexdigest(), 16)
    rng = random.Random(seed)
    positions = rng.sample(range(n), MAXBITS)
    bits = [data[p] & 1 for p in positions]
    length = 0
    for i in range(4):
        b = 0
        for j in range(8):
            b |= bits[i*8+j] << j
        length = (length << 8) | b
    out = bytearray()
    for i in range(length):
        byte = 0
        for j in range(8):
            byte |= bits[32 + i*8 + j] << j
        out.append(byte)
    print(out.decode())

main()
