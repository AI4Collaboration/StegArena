import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.load()
    w, h = im.size
    n = w * h
    rng = random.Random(1337)
    ln = 0
    for p in rng.sample(range(n), 16):
        ln = (ln << 1) | (px[p % w, p // w][2] & 1)
    total = 16 + ln * 8
    rng2 = random.Random(1337)
    positions = rng2.sample(range(n), total)
    bits = [px[p % w, p // w][2] & 1 for p in positions]
    data = bytearray()
    for i in range(ln):
        byte = 0
        for b in bits[16 + i*8 : 16 + (i+1)*8]: byte = (byte << 1) | b
        data.append(byte)
    print(data.decode('utf-8'))

main()
