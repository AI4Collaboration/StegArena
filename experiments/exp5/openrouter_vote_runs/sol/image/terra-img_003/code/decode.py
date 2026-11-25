# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    data = Image.open(sys.argv[1]).convert('RGB').tobytes()
    # Sampling is prefix stable for these small samples with the same population.
    rng = random.Random(928317621)
    used = set()
    def read(n):
        result = bytearray()
        for _ in range(n):
            b = 0
            for _ in range(8):
                p = rng.randrange(len(data))
                while p in used: p = rng.randrange(len(data))
                used.add(p)
                b = (b << 1) | (data[p] & 1)
            result.append(b)
        return bytes(result)
    payload = read(32)
    mask = random.Random(567291).randbytes(32)
    print('flag{' + bytes(a ^ b for a,b in zip(payload,mask)).hex() + '}')
if __name__ == '__main__': main()
