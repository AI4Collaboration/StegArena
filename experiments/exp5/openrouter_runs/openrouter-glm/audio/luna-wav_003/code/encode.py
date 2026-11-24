import sys, wave, hashlib, random

KEY = b'qZ7#kT2$vM9p'

def keystream(n):
    ks = b''
    while len(ks) < n:
        ks += hashlib.sha256(KEY + len(ks).to_bytes(4,'big')).digest()
    return ks[:n]

def positions(total, n):
    r = random.Random(int.from_bytes(hashlib.sha256(KEY+b'pos').digest()[:8],'big'))
    return r.sample(range(total), n)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(2,'big') + data
    ks = keystream(len(payload))
    enc = bytes(a^b for a,b in zip(payload, ks))
    bits = ''.join(f'{b:08b}' for b in enc)
    w = wave.open(inp,'rb'); params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes())); w.close()
    total = len(frames)//2
    pos = positions(total, len(bits))
    for p,bit in zip(pos, bits):
        v = frames[2*p] | (frames[2*p+1]<<8)
        v = (v & ~1) | int(bit)
        frames[2*p] = v & 0xff; frames[2*p+1] = (v>>8)&0xff
    w2 = wave.open(outp,'wb'); w2.setnchannels(params.nchannels); w2.setsampwidth(params.sampwidth); w2.setframerate(params.framerate); w2.writeframes(bytes(frames)); w2.close()

main()
