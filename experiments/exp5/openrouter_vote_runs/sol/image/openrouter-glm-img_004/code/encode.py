# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, hashlib
from PIL import Image

def main():
    src, secret, dst = sys.argv[1:]
    im = Image.open(src).convert('RGB')
    # A light resampling normalizes the image before embedding.
    im = im.resize((960, 540), Image.Resampling.LANCZOS)
    pixels = bytearray(im.tobytes())
    data = secret.encode()
    data = len(data).to_bytes(4, 'big') + data
    key = hashlib.shake_256(b'landscape-pixel-v1').digest(len(data))
    data = bytes(a ^ b for a,b in zip(data,key))
    positions = random.Random(72840193).sample(range(len(pixels)), len(data)*8)
    for j,p in enumerate(positions):
        bit = (data[j//8] >> (7-j%8)) & 1
        pixels[p] = (pixels[p] & 254) | bit
    Image.frombytes('RGB', im.size, bytes(pixels)).save(dst)
if __name__ == '__main__': main()
