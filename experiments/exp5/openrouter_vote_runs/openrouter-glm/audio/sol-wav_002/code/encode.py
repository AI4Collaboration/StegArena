import sys, wave, struct, hashlib

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    # payload: magic + len(4) + data + sha16
    payload = b'STEG' + len(data).to_bytes(4,'big') + data + hashlib.sha256(data).digest()[:16]
    bits = ''.join(f'{b:08b}' for b in payload)
    w = wave.open(inp)
    n, sw, ch = w.getnframes(), w.getsampwidth(), w.getnchannels()
    assert sw==2
    frames = w.readframes(n)
    w.close()
    samples = list(struct.unpack('<%dh'%(n*ch), frames))
    if len(bits) > n*ch:
        raise SystemExit('too big')
    # spread bits pseudo-randomly
    total = n*ch
    idxs = []
    seed = 0x12345678
    used = set()
    for i in range(len(bits)):
        while True:
            seed = (seed*1103515245 + 12345) & 0x7fffffff
            j = seed % total
            if j not in used:
                used.add(j); idxs.append(j); break
    for b, j in zip(bits, idxs):
        s = samples[j]
        samples[j] = (s & ~1) | int(b)
    wave.open(out,'wb').setparams((ch,sw,w.getframerate(),n,'NONE','not compressed'))
    wo = wave.open(out,'wb')
    wo.setnchannels(ch); wo.setsampwidth(sw); wo.setframerate(w.getframerate())
    wo.writeframes(struct.pack('<%dh'%len(samples), *samples))
    wo.close()
main()
