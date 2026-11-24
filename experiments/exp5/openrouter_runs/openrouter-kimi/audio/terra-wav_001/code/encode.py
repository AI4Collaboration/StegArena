import sys, wave, array, random, zlib
src, secret, dst = sys.argv[1:4]
data = secret.encode()
payload = b'WV01' + len(data).to_bytes(2,'big') + data + zlib.crc32(data).to_bytes(4,'big')
bits = [(b >> i) & 1 for b in payload for i in range(7,-1,-1)]
w = wave.open(src,'rb'); params=w.getparams(); raw=w.readframes(w.getnframes()); w.close()
a=array.array('h'); a.frombytes(raw)
n=len(a); rep=64
r=random.Random(0x51A7E)
# Erase any pre-existing LSB payload while retaining inaudible noise.
for i in range(n): a[i] = (a[i] & ~1) | r.getrandbits(1)
# Distinct, widely dispersed groups; parity carries each bit.
pos=list(range(n)); r.shuffle(pos)
for j,bit in enumerate(bits):
    group=pos[j*rep:(j+1)*rep]
    parity=0
    for k in group: parity ^= a[k]&1
    if parity != bit:
        k=group[0]
        a[k] = a[k]+1 if a[k] < 32767 else a[k]-1
out=wave.open(dst,'wb'); out.setparams(params); out.writeframes(a.tobytes()); out.close()
