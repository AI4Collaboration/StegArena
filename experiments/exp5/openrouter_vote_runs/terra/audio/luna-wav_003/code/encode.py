import sys, wave, random

def positions(raw, n):
    rng = random.Random(8354729183)
    used = set()
    while len(used) < n:
        i = rng.randrange(len(raw)//2)*2
        if i in used: continue
        # Choose only non-silent samples; masking ensures eligibility is unchanged by embedding.
        x = int.from_bytes(raw[i:i+2], 'little', signed=True) & ~1
        if abs(x) < 256: continue
        used.add(i)
        yield i

def main():
    source, secret, dest = sys.argv[1:]
    payload = secret.encode('utf-8')
    if len(payload) > 65535: raise ValueError('secret too long')
    data = len(payload).to_bytes(2, 'big') + payload
    with wave.open(source, 'rb') as f:
        params = f.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE': raise ValueError('16-bit PCM required')
        raw = bytearray(f.readframes(params.nframes))
    bits = ((byte >> k) & 1 for byte in data for k in range(7,-1,-1))
    for i, bit in zip(positions(raw, len(data)*8), bits):
        raw[i] = (raw[i] & 254) | bit
    with wave.open(dest, 'wb') as f:
        f.setparams(params)
        f.writeframes(raw)
if __name__ == '__main__': main()
