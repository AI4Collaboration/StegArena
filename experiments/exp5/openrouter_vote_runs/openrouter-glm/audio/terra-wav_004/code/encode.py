import sys, wave, hashlib

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    w = wave.open(inp,'rb'); params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes())); w.close()
    n = len(frames)//2
    positions=[]; seen=set()
    for i in range(len(bits)):
        while True:
            h = hashlib.sha256(str(i).encode()+b'|audio-index').hexdigest()
            p = int(h[:16],16) % n
            if p not in seen:
                seen.add(p); positions.append(p); break
    for i,b in enumerate(bits):
        p = positions[i]
        v = frames[2*p] | (frames[2*p+1]<<8)
        # embed in 2nd bit
        v = (v & ~2) | (int(b)<<1)
        frames[2*p] = v & 0xff; frames[2*p+1] = (v>>8)&0xff
    w = wave.open(out,'wb'); w.setparams(params); w.writeframes(bytes(frames)); w.close()
main()
