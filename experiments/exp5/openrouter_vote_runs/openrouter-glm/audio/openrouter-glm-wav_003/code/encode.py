import sys, wave, struct

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp)
    params = w.getparams()
    n = w.getnframes()
    raw = w.readframes(n)
    w.close()
    samples = list(struct.unpack('<%dh' % (n*params.nchannels), raw))
    payload = len(secret).to_bytes(4,'big') + secret
    bits = ''.join(f'{b:08b}' for b in payload)
    total = len(samples)
    step = total // len(bits)
    for i, b in enumerate(bits):
        p = i*step
        samples[p] = (samples[p] & ~1) | int(b)
    raw2 = struct.pack('<%dh' % len(samples), *samples)
    w2 = wave.open(out, 'wb')
    w2.setparams(params)
    w2.writeframes(raw2)
    w2.close()

main()
