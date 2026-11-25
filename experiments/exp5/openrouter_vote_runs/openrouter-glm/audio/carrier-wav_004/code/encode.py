import sys, wave

CAP = 4096  # capacity in bits

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    bits = []
    for byte in payload:
        for i in range(7,-1,-1): bits.append((byte>>i)&1)
    if len(bits) > CAP: raise SystemExit("too long")
    w = wave.open(inp,'rb'); params = w.getparams()
    frames = bytearray(w.readframes(params.nframes)); w.close()
    nch = params.nchannels; sw = params.sampwidth
    nframes = params.nframes
    step = max(1, nframes // CAP)
    for idx,bit in enumerate(bits):
        f = idx*step
        if f >= nframes: break
        off = f*sw*nch
        v = frames[off]
        if (v & 1) != bit:
            # LSB matching: +/-1 to preserve value distribution
            if v == 255: v -= 1
            elif v == 0: v += 1
            elif idx % 2 == 0: v += 1
            else: v -= 1
            frames[off] = v
    wo = wave.open(outp,'wb'); wo.setparams(params); wo.writeframes(bytes(frames)); wo.close()
main()
