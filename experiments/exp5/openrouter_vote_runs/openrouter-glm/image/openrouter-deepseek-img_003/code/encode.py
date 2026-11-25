import sys, random
from PIL import Image

SEED = 1337
MAXBITS = 4096

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    im = Image.open(inp).convert('RGBA')
    w,h = im.size
    px = im.load()
    payload = len(secret).to_bytes(2,'big') + secret
    rnd = random.Random(SEED)
    positions = rnd.sample(range(w*h), MAXBITS)
    keystream = [rnd.randrange(256) for _ in range(MAXBITS//8)]
    payload = bytes(b ^ keystream[i] for i,b in enumerate(payload))
    bits = ''.join(f'{b:08b}' for b in payload)
    for pos, bit in zip(positions, bits):
        x, y = pos % w, pos // w
        r,g,b,a = px[x,y]
        px[x,y] = (r,g,(b & ~1)|int(bit),a)
    im.save(out, 'PNG')

main()
