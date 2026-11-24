import sys, wave, hashlib, struct

inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
w = wave.open(inp, 'rb')
params = w.getparams()
frames = w.readframes(w.getnframes())
w.close()

data = bytearray(secret)
seed = int(hashlib.sha256(b'steg-v3').hexdigest(), 16)
def prng(n, mod):
    x = seed; res=[]
    for _ in range(n):
        x = (x*6364136223846793005 + 1442695040888963407) & ((1<<64)-1)
        res.append((x>>33) % mod)
    return res

payload = bytearray(struct.pack('>H', len(data)) + bytes(data))
ks = prng(len(payload), 256)
for i in range(len(payload)):
    payload[i] ^= ks[i]
nbits = len(payload)*8

nsamples = len(frames)//2
# spread bits: positions spaced far apart, only in right channel (odd indices)
positions = prng(nbits, nsamples//2)
positions = [2*i+1 for i in positions]
samples = list(struct.unpack('<%dh' % nsamples, frames[:nsamples*2]))
for i in range(nbits):
    bit = (payload[i//8] >> (7 - i%8)) & 1
    idx = positions[i]
    if (samples[idx] & 1) != bit:
        samples[idx] ^= 1

w = wave.open(out, 'wb')
w.setparams(params)
w.writeframes(struct.pack('<%dh' % nsamples, *samples))
w.close()
