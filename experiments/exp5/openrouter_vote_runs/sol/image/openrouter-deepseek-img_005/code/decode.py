# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image

def main():
    data = Image.open(sys.argv[1]).convert('RGB').tobytes()
    positions = random.Random(734926198).sample(range(len(data)), min(len(data),8192))
    def read(start, count):
        out=bytearray()
        for i in range(start, start+count*8,8):
            b=0
            for p in positions[i:i+8]: b=(b<<1)|(data[p]&1)
            out.append(b)
        return bytes(out)
    length=int.from_bytes(read(0,2),'big')
    print(read(16,length).decode())
if __name__ == '__main__': main()
