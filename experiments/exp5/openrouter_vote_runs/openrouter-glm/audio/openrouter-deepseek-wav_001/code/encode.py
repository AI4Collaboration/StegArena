import sys, wave

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    nch = params.nchannels; sw = params.sampwidth
    bpf = nch*sw
    need = len(payload)*8
    assert len(frames)//bpf*sw*nch >= need
    # spread bits across frames evenly
    total_samples = len(frames)//sw
    step = max(1, total_samples//need)
    idx = 0
    for i in range(need):
        while True:
            s = (idx*step) % total_samples
            off = s*sw
            break
        bit = (payload[i//8] >> (7-(i%8))) & 1
        frames[off] = (frames[off] & 0xFE) | bit
        idx += 1
    w2 = wave.open(out,'wb')
    w2.setparams(params)
    w2.writeframes(bytes(frames))
    w2.close()

main()
