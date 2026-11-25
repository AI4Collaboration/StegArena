import sys, random
from PIL import Image

SEED = 1337
MAXBITS = 4096

def main():
    im = Image.open(sys.argv[1]).convert('RGBA')
    w,h = im.size
    px = im.load()
    rnd = random.Random(SEED)
    positions = rnd.sample(range(w*h), MAXBITS)
    keystream = [rnd.randrange(256) for _ in range(MAXBITS//8)]
    def readbits(nb):
        bits=''
        for i in range(nb):
            p = positions[i]; x,y = p%w, p//w
            bits += str(px[x,y][2] & 1)
        return bits
    ln = int(readbits(16),2)
    nb = 16 + ln*8
    data = int(readbits(nb),2).to_bytes(nb//8,'big')
    data = bytes(b ^ keystream[i] for i,b in enumerate(data))
    print(data[2:].decode())

main()
