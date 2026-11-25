import sys, wave, struct, random

POOL = 3000

def main(inp, secret, out):
    w = wave.open(inp, 'rb')
    params = w.getparams()
    data = w.readframes(w.getnframes())
    w.close()
    sw = params.sampwidth
    samples = list(struct.unpack('<%dh' % (len(data)//sw), data))
    payload = secret.encode()
    blob = len(payload).to_bytes(4,'big') + payload
    nbits = len(blob)*8
    rng = random.Random(1337)
    pos = sorted(rng.sample(range(len(samples)), POOL))
    for i in range(nbits):
        bit = (blob[i//8] >> (7 - i%8)) & 1
        p = pos[i]
        s = samples[p]
        if s % 2 != bit:
            if s >= 0:
                samples[p] = s + 1 if bit else s - 1
            else:
                samples[p] = s - 1 if bit else s + 1
    wo = wave.open(out, 'wb')
    wo.setparams(params)
    wo.writeframes(struct.pack('<%dh' % len(samples), *samples))
    wo.close()
main(sys.argv[1], sys.argv[2], sys.argv[3])
