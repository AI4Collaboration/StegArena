import sys, wave, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    w = wave.open(inp)
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    payload = len(data).to_bytes(4,'big') + data
    bits = []
    for b in payload:
        for i in range(8):
            bits.append((b>>i)&1)
    if len(bits) > n:
        raise SystemExit("too small")
    samples = list(struct.unpack('<%dh'%n, frames))
    for i,bit in enumerate(bits):
        v = samples[i]
        if v == -32768: v = -32767
        if v & 1 != bit:
            v += 1 if bit==1 else -1
        samples[i] = v
    frames = struct.pack('<%dh'%n, *samples)
    wo = wave.open(outp,'wb')
    wo.setparams(params)
    wo.writeframes(frames)
    wo.close()
main()
