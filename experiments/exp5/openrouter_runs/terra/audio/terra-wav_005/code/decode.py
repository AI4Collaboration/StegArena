import sys, wave, random, struct, hashlib
with wave.open(sys.argv[1], 'rb') as f:
    params=f.getparams(); data=f.readframes(params.nframes)
if params.sampwidth != 2: raise ValueError('requires 16-bit PCM')
rng=random.Random(0x713A459D27B4C56)
seen=set()
def read_bytes(n):
    out=bytearray(n)
    for i in range(n*8):
        while True:
            p=rng.randrange(len(data)//2)
            if p not in seen:
                seen.add(p); break
        out[i//8] |= (data[p*2]&1) << (7-i%8)
    return bytes(out)
n=struct.unpack('>I', read_bytes(4))[0]
if n > 100000: raise ValueError('invalid payload length')
payload=read_bytes(n)
if read_bytes(8) != hashlib.sha256(payload).digest()[:8]: raise ValueError('invalid payload')
print(payload.decode('utf-8'))
