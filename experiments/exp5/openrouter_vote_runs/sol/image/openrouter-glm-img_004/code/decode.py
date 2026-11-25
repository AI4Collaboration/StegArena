# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, hashlib
from PIL import Image

def main():
    pixels = Image.open(sys.argv[1]).convert('RGB').tobytes()
    # Reproduce the sample using a full fixed-size schedule; sample's prefix
    # depends on requested length, so the encoder's supported framing is found
    # by testing the small expected message lengths.
    for length in range(0,4097):
        count = (length+4)*8
        if count > len(pixels): break
        positions = random.Random(72840193).sample(range(len(pixels)), count)
        raw = bytearray(length+4)
        for j,p in enumerate(positions): raw[j//8] |= (pixels[p]&1) << (7-j%8)
        key = hashlib.shake_256(b'landscape-pixel-v1').digest(length+4)
        data = bytes(a^b for a,b in zip(raw,key))
        if int.from_bytes(data[:4], 'big') == length:
            print(data[4:].decode()); return
    raise ValueError('No payload found')
if __name__ == '__main__': main()
