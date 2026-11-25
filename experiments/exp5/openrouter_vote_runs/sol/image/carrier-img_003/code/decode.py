# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    pixels = Image.open(sys.argv[1]).convert('RGB').tobytes()
    indexes = random.Random(90736421).sample(range(len(pixels)), 65536)
    def read(start, count):
        out = bytearray()
        for i in range(start, start+count):
            val = 0
            for j in range(8):
                val = (val << 1) | (pixels[indexes[i*8+j]] & 1)
            out.append(val)
        return bytes(out)
    size = int.from_bytes(read(0, 2), 'big')
    print(read(2, size).decode())
if __name__ == '__main__':
    main()
