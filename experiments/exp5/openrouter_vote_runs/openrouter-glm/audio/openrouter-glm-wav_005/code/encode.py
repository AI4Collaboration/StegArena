import sys, wave

SLOTS = 4096  # fixed number of bit slots

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(params.nframes))
    w.close()
    data = secret.encode()
    payload = b'STEG' + len(data).to_bytes(4,'big') + data
    assert len(payload)*8 <= SLOTS
    bits = []
    for b in payload:
        for i in range(8):
            bits.append((b>>i)&1)
    bits += [0]*(SLOTS-len(bits))
    total = len(frames)//2
    step = total // SLOTS
    for idx, bit in enumerate(bits):
        pos = idx*step
        v = frames[2*pos] | (frames[2*pos+1]<<8)
        if v >= 32768: v -= 65536
        v = (v & ~1) | bit
        if v < 0: v += 65536
        frames[2*pos] = v & 0xFF
        frames[2*pos+1] = (v>>8)&0xFF
    o = wave.open(outp, 'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()

main()
