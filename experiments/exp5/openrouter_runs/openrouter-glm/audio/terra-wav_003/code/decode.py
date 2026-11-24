import sys, wave, struct, random

f = sys.argv[1]
w = wave.open(f,'rb'); frames = w.readframes(w.getnframes()); w.close()
n = len(frames)//2
rng = random.Random(1337)
keystream = [rng.getrandbits(1) for _ in range(n)]

def read(total_bits):
    stride = max(1, n // (total_bits*4))
    bits=''
    for i in range(total_bits):
        idx = i*stride
        if idx >= n: return None
        v = struct.unpack_from('<h', frames, idx*2)[0]
        bits += str((v & 1) ^ keystream[idx])
    return bits

for guess in range(1, 300):
    total = 32 + guess*8
    if total*4 > n: break
    bits = read(total)
    if bits is None: break
    ln = int(bits[:32],2)
    if 0 < ln <= guess:
        try:
            print(int(bits[32:],2).to_bytes(ln,'big').decode()); sys.exit(0)
        except Exception: pass
print("DECODE FAILED")
