import sys, wave, random

SEED = 133742

def positions(n, count, start=0):
    r = random.Random(SEED)
    idx = list(range(start, n))
    r.shuffle(idx)
    return sorted(idx[:count])

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    bits = []
    for b in payload:
        for i in range(7,-1,-1):
            bits.append((b>>i)&1)
    w = wave.open(inp,'rb')
    params = w.getparams()
    nframes = min(w.getnframes(), params.framerate*10)
    frames = bytearray(w.readframes(nframes))
    w.close()
    if len(bits) > len(frames)//2:
        raise SystemExit("too small")
    # skip first 1000 bytes, spread over rest
    pos = positions(len(frames)-1000, len(bits), start=1000)
    for p,bit in zip(pos,bits):
        frames[p] = (frames[p] & 0xFE) | bit
    w2 = wave.open(outp,'wb')
    w2.setparams((params.nchannels, params.sampwidth, params.framerate, nframes, 'NONE', 'not compressed'))
    w2.writeframes(bytes(frames))
    w2.close()

main()
