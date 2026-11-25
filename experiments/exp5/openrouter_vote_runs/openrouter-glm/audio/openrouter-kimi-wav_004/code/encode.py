import sys, wave, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    # header: magic + 4-byte length
    payload = b'STG1' + len(data).to_bytes(4,'big') + data
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    n = params.nframes*params.nchannels
    bits = ''.join(f'{b:08b}' for b in payload)
    if len(bits) > n:
        raise SystemExit('too large')
    samples = list(struct.unpack('<%dh'%n, frames))
    # spread bits evenly across samples
    step = n // len(bits)
    for i,b in enumerate(bits):
        idx = i*step
        s = samples[idx]
        samples[idx] = (s & ~1) | int(b)
    frames = struct.pack('<%dh'%n, *samples)
    o = wave.open(outp,'wb')
    o.setparams(params)
    o.writeframes(frames)
    o.close()

main()
