import sys, wave, struct, random

def main(inp, secret, outp):
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    n = len(frames)//2
    rnd = random.Random(1337)
    perm = list(range(n))
    rnd.shuffle(perm)
    samples = list(struct.unpack('<%dh'%n, frames[:n*2]))
    for i in range(len(payload)*8):
        byte = payload[i//8]
        bit = (byte >> (7 - i%8)) & 1
        p = perm[i]
        samples[p] = (samples[p] & ~1) | bit
    frames2 = struct.pack('<%dh'%n, *samples) + frames[n*2:]
    o = wave.open(outp, 'wb')
    o.setparams(params)
    o.writeframes(frames2)
    o.close()

main(sys.argv[1], sys.argv[2], sys.argv[3])
