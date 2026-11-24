# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, struct
from PIL import Image

def positions(size, count):
    return random.Random(87139341).sample(range(size), count)

def main():
    src, secret, dst = sys.argv[1:]
    im = Image.open(src).convert('RGB')
    im = im.resize((832, 470), Image.Resampling.LANCZOS)
    data = bytearray(im.tobytes())
    raw = secret.encode()
    payload = struct.pack('>H', len(raw)) + raw
    bits = [(b >> k) & 1 for b in payload for k in range(7,-1,-1)]
    for p, bit in zip(positions(len(data),len(bits)),bits):
        data[p] = (data[p] & 254) | bit
    Image.frombytes('RGB',im.size,bytes(data)).save(dst)
if __name__ == '__main__': main()
