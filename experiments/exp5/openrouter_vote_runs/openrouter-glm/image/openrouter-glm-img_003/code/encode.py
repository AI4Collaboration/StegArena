import sys, hashlib
from PIL import Image
src, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
img = Image.open(src).convert('RGB')
w,h = img.size
px = img.load()
payload = len(secret).to_bytes(4,'big') + secret
n = w*h
# deterministic PRNG positions
def positions(key):
    i = 0
    while True:
        hsh = hashlib.sha256(key + i.to_bytes(4,'big')).digest()
        for j in range(0,32,4):
            yield int.from_bytes(hsh[j:j+4],'big') % n
        i += 1
gen = positions(b'lsbkey2')
for k,bit in enumerate(''.join(f'{b:08b}' for b in payload)):
    idx = next(gen)
    x,y = idx % w, idx // w
    c = (k) % 3
    r,g,b = px[x,y]
    v = [r,g,b]
    v[c] = (v[c] & 0xFE) | int(bit)
    px[x,y] = tuple(v)
img.save(out, format='PNG', optimize=False)
