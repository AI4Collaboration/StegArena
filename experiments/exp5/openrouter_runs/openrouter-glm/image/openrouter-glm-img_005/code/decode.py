import sys, hashlib, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    w, h = im.size
    px = im.load()
    total = w * h * 3
    seed = hashlib.sha256(b'stego-key-v2').digest()
    idx = list(range(total))
    rnd = random.Random(seed)
    for i in range(total - 1, 0, -1):
        j = rnd.randrange(i + 1)
        idx[i], idx[j] = idx[j], idx[i]
    def bit_at(k):
        p = idx[k]
        pi, ch = divmod(p, 3)
        y, x = divmod(pi, w)
        return ([px[x, y]][0][ch]) & 1
    n = 0
    for k in range(32):
        n = (n << 1) | bit_at(k)
    data = bytearray()
    for i in range(n):
        byte = 0
        for k in range(8):
            byte = (byte << 1) | bit_at(32 + i * 8 + k)
        data.append(byte)
    print(data.decode('utf-8'))

main()
