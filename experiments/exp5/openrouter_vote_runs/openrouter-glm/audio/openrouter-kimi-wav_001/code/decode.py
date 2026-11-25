import sys, wave, struct, random

def main():
    f = sys.argv[1]
    w = wave.open(f)
    nf = w.getnframes()
    raw = w.readframes(nf)
    w.close()
    floats = struct.unpack('<%df' % (len(raw)//4), raw)
    nsamp = len(floats)
    MAXB = 256
    nbits = 32 + MAXB*8
    REPS = 20
    rng = random.Random(20240607)
    positions = rng.sample(range(nsamp), nbits*REPS)
    bits = []
    k = 0
    for i in range(nbits):
        votes = 0
        for r in range(REPS):
            p = positions[k]; k += 1
            votes += int(round(floats[p]*32768.0)) & 1
        bits.append(1 if votes*2 > REPS else 0)
    L = 0
    for b in bits[:32]:
        L = (L<<1)|b
    data = bytearray()
    for i in range(L):
        byte = 0
        for b in bits[32+i*8:32+i*8+8]:
            byte = (byte<<1)|b
        data.append(byte)
    print(data.decode())

main()
