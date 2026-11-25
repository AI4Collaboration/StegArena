import sys, wave, random

def main(f):
    w = wave.open(f)
    data = w.readframes(w.getnframes())
    w.close()
    rnd = random.Random(0x5eed1234)
    positions = rnd.sample(range(0, len(data)//2, 2), 16)
    ln = 0
    for pos in positions:
        ln = (ln<<1) | (data[pos*2] & 1)
    positions = rnd.sample(range(0, len(data)//2, 2), ln*8)
    payload = bytearray(ln)
    for i,pos in enumerate(positions):
        payload[i//8] |= (data[pos*2] & 1) << (7 - i%8)
    print(payload.decode())

main(sys.argv[1])
