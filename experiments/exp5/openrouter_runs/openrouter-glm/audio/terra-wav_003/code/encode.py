import sys, wave, struct, random

inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
w = wave.open(inp,'rb'); params = w.getparams()
allframes = w.readframes(w.getnframes()); w.close()
rate = params.framerate; ch = params.nchannels; sw = params.sampwidth
maxframes = rate*ch*5
frames = bytearray(allframes[:maxframes*sw])
params = params._replace(nframes=len(frames)//sw)
n = len(frames)//2

data = len(secret).to_bytes(4,'big') + secret
bits = ''.join(f'{b:08b}' for b in data)

rng = random.Random(1337)
keystream = [rng.getrandbits(1) for _ in range(n)]
stride = max(1, n // (len(bits)*4))
for i,b in enumerate(bits):
    idx = i*stride
    if idx >= n: break
    v = struct.unpack_from('<h', frames, idx*2)[0]
    struct.pack_into('<h', frames, idx*2, (v & ~1) | (keystream[idx] ^ int(b)))
for idx in range(n):
    if idx % stride != 0 or idx//stride >= len(bits):
        v = struct.unpack_from('<h', frames, idx*2)[0]
        if (v & 1) != keystream[idx]:
            struct.pack_into('<h', frames, idx*2, (v & ~1) | keystream[idx])

o = wave.open(out,'wb'); o.setparams(params); o.writeframes(bytes(frames)); o.close()
