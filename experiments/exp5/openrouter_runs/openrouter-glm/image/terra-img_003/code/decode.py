import sys
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    px = im.load()
    w, h = im.size
    n = w*h
    state = 123456789
    def next_idx():
        nonlocal state
        while True:
            state = (state*6364136223846793005 + 1442695040888963407) % (1<<64)
            return state % n
    def read_bits(count):
        seen = set()
        out = []
        got = 0
        while got < count:
            i = next_idx()
            if i in seen: continue
            seen.add(i)
            x, y = i % w, i // w
            out.append(px[x,y][0] & 1)
            got += 1
        return out
    bits = read_bits(32)
    ln = int(''.join(map(str,bits)), 2)
    bits = read_bits(ln*8)
    data = bytes(int(''.join(map(str,bits[j:j+8])),2) for j in range(0,len(bits),8))
    print(data.decode())

main()
