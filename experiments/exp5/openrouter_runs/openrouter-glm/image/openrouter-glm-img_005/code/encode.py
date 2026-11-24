import sys, hashlib, random
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4, 'big') + data
    im = Image.open(inp).convert('RGB')
    w, h = im.size
    px = im.load()
    total = w * h * 3
    seed = hashlib.sha256(b'stego-key-v2').digest()
    idx = list(range(total))
    rnd = random.Random(seed)
    for i in range(total - 1, 0, -1):
        j = rnd.randrange(i + 1)
        idx[i], idx[j] = idx[j], idx[i]
    # 1) destroy any pre-existing row-major LSB message by propagating
    #    each pixel's LSBs from the pixel to its left (preserves natural
    #    neighbor correlation, removes sequential payloads).
    for y in range(h):
        for x in range(w - 1, 0, -1):
            r, g, b = px[x, y]
            lr, lg, lb = px[x - 1, y]
            px[x, y] = ((r & 0xFE) | (lr & 1),
                        (g & 0xFE) | (lg & 1),
                        (b & 0xFE) | (lb & 1))
    # 2) embed payload bits at keyed pseudo-random positions in the LSB
    bits = ''.join(f'{byte:08b}' for byte in payload)
    for k, bit in enumerate(bits):
        p = idx[k]
        pi, ch = divmod(p, 3)
        y, x = divmod(pi, w)
        r, g, b = px[x, y]
        v = [r, g, b][ch]
        v = (v & 0xFE) | int(bit)
        if ch == 0: px[x, y] = (v, g, b)
        elif ch == 1: px[x, y] = (r, v, b)
        else: px[x, y] = (r, g, v)
    im.save(outp, 'PNG')

main()
