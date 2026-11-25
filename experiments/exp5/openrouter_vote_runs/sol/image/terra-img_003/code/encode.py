# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, io
from PIL import Image

def positions(n, k):
    return random.Random(928317621).sample(range(n), k)

def main():
    src, secret, dst = sys.argv[1:]
    image = Image.open(src).convert('RGB')
    image = image.resize((1440, 810), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    image.save(buf, format='JPEG', quality=92)
    buf.seek(0)
    image = Image.open(buf).convert('RGB')
    data = bytearray(image.tobytes())
    payload = bytes.fromhex(secret[5:-1])
    mask = random.Random(567291).randbytes(len(payload))
    payload = bytes(a ^ b for a,b in zip(payload,mask))
    bits = [(b >> i) & 1 for b in payload for i in range(7, -1, -1)]
    for p, bit in zip(positions(len(data), len(bits)), bits):
        data[p] = (data[p] & 254) | bit
    Image.frombytes('RGB', image.size, bytes(data)).save(dst)
if __name__ == '__main__': main()
