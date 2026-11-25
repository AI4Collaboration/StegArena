import sys, wave, struct, random

def main(f):
    w = wave.open(f, 'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    samples = struct.unpack('<%dh'%n, frames[:n*2])
    rnd = random.Random(1337)
    # need to know length: read first 32 bits
    idx = rnd.sample(range(n), 8*1024*1024 if False else 0)
    # regenerate deterministically: we must sample enough; do incremental
    # simpler: sample range in same order as encoder for max needed
    # encoder sampled len(payload)*8 positions; we don't know that. Read 32 bits first.
    # random.sample order depends on total k, so instead use a fixed permutation approach:
    # fallback: use shuffle of full index list
    perm = list(range(n))
    rnd.shuffle(perm)
    bits = [samples[p] & 1 for p in perm[:32]]
    ln = 0
    for b in bits: ln = (ln<<1)|b
    payload_bits = 32 + ln*8
    bits = [samples[p] & 1 for p in perm[:payload_bits]]
    by = bytearray()
    for i in range(0, len(bits), 8):
        v=0
        for b in bits[i:i+8]: v=(v<<1)|b
        by.append(v)
    print(by[4:4+ln].decode())

main(sys.argv[1])
