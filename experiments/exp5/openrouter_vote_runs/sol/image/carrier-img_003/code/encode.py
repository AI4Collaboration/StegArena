# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def positions(n, k):
    return random.Random(90736421).sample(range(n), k)

def main():
    source, secret, target = sys.argv[1:]
    image = Image.open(source).convert('RGB').resize((1600,900))
    pixels = bytearray(image.tobytes())
    payload = secret.encode()
    data = len(payload).to_bytes(2, 'big') + payload
    indexes = positions(len(pixels), 65536)
    for i in range(len(data)*8):
        p = indexes[i]
        pixels[p] = (pixels[p] & 254) | ((data[i//8] >> (7-i%8)) & 1)
    Image.frombytes('RGB', image.size, bytes(pixels)).save(target, compress_level=9)
if __name__ == '__main__':
    main()
