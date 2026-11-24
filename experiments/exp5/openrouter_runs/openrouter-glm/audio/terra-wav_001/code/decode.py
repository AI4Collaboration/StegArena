import sys, wave, struct, hashlib

f = sys.argv[1]
w = wave.open(f, 'rb')
frames = w.readframes(w.getnframes())
w.close()
nsamples = len(frames)//2
samples = struct.unpack('<%dh' % nsamples, frames[:nsamples*2])

seed = int(hashlib.sha256(b'steg-v3').hexdigest(), 16)
def prng(n, mod):
    x = seed; res=[]
    for _ in range(n):
        x = (x*6364136223846793005 + 1442695040888963407) & ((1<<64)-1)
        res.append((x>>33) % mod)
    return res

def read(nbits):
    positions = prng(nbits, nsamples//2)
    bits = ''.join(str(samples[2*i+1]&1) for i in positions)
    return int(bits,2).to_bytes(nbits//8,'big')

hdr = read(16)
ks = prng(2, 256)
hdr = bytes(hdr[i]^ks[i] for i in range(2))
ln = struct.unpack('>H', hdr)[0]
nbits = 16 + ln*8
enc = read(nbits)
ks = prng(nbits//8, 256)
payload = bytes(enc[i]^ks[i] for i in range(nbits//8))
print(payload[2:].decode())
