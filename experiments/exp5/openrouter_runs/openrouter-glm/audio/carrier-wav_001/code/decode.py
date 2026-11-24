import sys, wave, struct, random

def indices(n, count):
    r = random.Random(1337)
    return r.sample(range(n), count)

def main():
    w = wave.open(sys.argv[1])
    frames = w.readframes(w.getnframes()); w.close()
    n = len(frames)//2
    samples = struct.unpack('<%dh'%n, frames)
    # read length first: 2 bytes -> 48 bits
    idx = indices(n, 48)
    bits = ''.join(str(samples[i]&1) for i in idx)
    raw = ''.join(bits[i:i+3][0] for i in range(0,48,3))
    ln = int(raw, 2)
    total = (2+ln)*8*3
    idx = indices(n, total)
    bits = ''.join(str(samples[i]&1) for i in idx)
    raw = ''.join(bits[i:i+3][0] for i in range(0,total,3))
    b = bytes(int(raw[i:i+8],2) for i in range(0,len(raw),8))
    print(b[2:2+ln].decode())
main()
