import sys, random
from PIL import Image
import numpy as np

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    arr = np.array(im)
    h,w,_ = arr.shape
    n = h*w*3
    rng = random.Random(1337)
    positions = list(range(n))
    rng.shuffle(positions)
    flat = arr.reshape(-1,3)
    def getbit(pos):
        return flat[pos//3, pos%3] & 1
    # read length
    lb = ''.join(str(getbit(positions[i])) for i in range(32))
    length = int(lb,2)
    bits = ''.join(str(getbit(positions[i])) for i in range(32, 32+length*8))
    data = bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
    print(data.decode('utf-8'))

main()
