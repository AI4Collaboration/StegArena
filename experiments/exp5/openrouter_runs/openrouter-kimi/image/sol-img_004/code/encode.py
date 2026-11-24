# /// script
# dependencies = ["pillow"]
# ///
import sys, hashlib, random, zlib
from PIL import Image

def main():
    src, secret, dst = sys.argv[1:4]
    data = secret.encode()
    payload = len(data).to_bytes(2,'big') + data + zlib.crc32(data).to_bytes(4,'big')
    bits = ''.join(f'{b:08b}' for b in payload)
    im = Image.open(src).convert('RGB')
    px = list(im.getdata())
    n = len(px)*3
    # Replace the cover's randomized LSB plane with its correlated bit-1 plane.
    px = [((r&254)|0, g&254, b&254) for r,g,b in px]
    rng = random.Random(hashlib.sha256(b'quiet-watercolor-v1').digest())
    positions = rng.sample(range(n), len(bits))
    for pos, bit in zip(positions,bits):
        p,c = divmod(pos,3)
        v = list(px[p]); v[c] = (v[c]&254)|int(bit); px[p]=tuple(v)
    im.putdata(px); im.save(dst, optimize=True)
if __name__=='__main__': main()
