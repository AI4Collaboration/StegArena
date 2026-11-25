import sys, wave, struct, random

POOL = 3000

def main(f):
    w = wave.open(f, 'rb')
    params = w.getparams()
    data = w.readframes(w.getnframes())
    w.close()
    sw = params.sampwidth
    samples = struct.unpack('<%dh' % (len(data)//sw), data)
    rng = random.Random(1337)
    pos = sorted(rng.sample(range(len(samples)), POOL))
    bits = 0
    for p in pos:
        bits = (bits<<1) | (samples[p] & 1)
    blob = bits.to_bytes(POOL//8, 'big')
    ln = int.from_bytes(blob[:4],'big')
    if 0 < ln < 1000 and 32+ln*8 <= POOL:
        print(blob[4:4+ln].decode())
    else:
        print("FAILED")
main(sys.argv[1])
