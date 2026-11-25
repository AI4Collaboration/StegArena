import sys, wave, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    raw = w.readframes(n)
    w.close()
    sw = params.sampwidth
    assert sw == 2
    samples = list(struct.unpack('<%dh' % (len(raw)//2), raw))
    # payload: magic(4) + len(4) + data
    payload = b'STEG' + len(data).to_bytes(4,'big') + data
    nbits = len(payload)*8
    # spread bits across samples with a stride
    total = len(samples)
    stride = max(1, total // (nbits*4))  # use 1/4 of samples
    idx = 0
    for i in range(nbits):
        pos = (i*stride) % total
        bit = (payload[i//8] >> (7 - i%8)) & 1
        s = samples[pos]
        samples[pos] = (s & ~1) | bit
    raw2 = struct.pack('<%dh' % len(samples), *samples)
    w2 = wave.open(outp, 'wb')
    w2.setparams(params)
    w2.writeframes(raw2)
    w2.close()

main()
