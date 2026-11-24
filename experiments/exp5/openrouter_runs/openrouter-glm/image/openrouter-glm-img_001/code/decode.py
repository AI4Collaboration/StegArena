import sys, random
from PIL import Image

def main():
    img = Image.open(sys.argv[1]).convert('RGB')
    px = img.load()
    w, h = img.size
    total = w * h
    rng = random.Random(20240607)
    # read header bits first
    hdr_pos = rng.sample(range(total), 32)
    hdr = ''
    for p in hdr_pos:
        y, x = divmod(p, w)
        hdr += str(px[x, y][1] & 1)
    n = int(hdr, 2)
    nb = 4 + n
    # regenerate full sample deterministically
    rng2 = random.Random(20240607)
    positions = rng2.sample(range(total), nb * 8)
    bits = ''
    for p in positions:
        y, x = divmod(p, w)
        bits += str(px[x, y][1] & 1)
    payload = int(bits, 2).to_bytes(nb, 'big')
    print(payload[4:].decode('utf-8'))

main()
