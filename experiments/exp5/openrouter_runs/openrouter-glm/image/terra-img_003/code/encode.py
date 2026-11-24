import sys
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    im = Image.open(inp).convert("RGB")
    px = im.load()
    w, h = im.size
    data = len(secret).to_bytes(4,'big') + secret
    bits = ''.join(f"{b:08b}" for b in data)
    n = w*h
    # pseudo-random pixel order
    seed = 123456789
    state = seed
    order = []
    seen = set()
    # simple LCG permutation over indices
    def next_idx():
        nonlocal state
        while True:
            state = (state*6364136223846793005 + 1442695040888963407) % (1<<64)
            return state % n
    count = 0
    while count < len(bits):
        i = next_idx()
        if i in seen: continue
        seen.add(i)
        order.append(i)
        count += 1
    for k, bit in enumerate(bits):
        i = order[k]
        x, y = i % w, i // w
        r, g, b = px[x, y]
        r = (r & 0xFE) | int(bit)
        px[x, y] = (r, g, b)
    im.save(outp, "PNG")

main()
