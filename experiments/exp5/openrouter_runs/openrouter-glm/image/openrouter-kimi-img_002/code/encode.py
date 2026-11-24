import sys, random
from PIL import Image

SEED = 1337

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    im = Image.open(inp).convert('RGB')
    w,h = im.size
    n = w*h
    rng = random.Random(SEED)
    positions = rng.sample(range(n), len(bits))
    px = im.load()
    for bit,pos in zip(bits, positions):
        x,y = pos % w, pos // w
        r,g,b = px[x,y]
        px[x,y] = (r,g,(b & 0xFE) | int(bit))
    im.save(outp, 'PNG')
    print(f"embedded {len(bits)} bits at {len(positions)} scattered positions")
main()
