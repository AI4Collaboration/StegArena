# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def positions(size, n):
    return random.Random(734926198).sample(range(size), min(size, 8192))[:n]

def main():
    src, secret, dst = sys.argv[1:]
    image = Image.open(src).convert('RGB')
    data = bytearray(image.tobytes())
    payload = secret.encode()
    payload = len(payload).to_bytes(2, 'big') + payload
    bits = [(b >> k) & 1 for b in payload for k in range(7,-1,-1)]
    for p, bit in zip(positions(len(data), len(bits)), bits):
        data[p] = (data[p] & 254) | bit
    Image.frombytes('RGB', image.size, bytes(data)).save(dst)
if __name__ == '__main__': main()
