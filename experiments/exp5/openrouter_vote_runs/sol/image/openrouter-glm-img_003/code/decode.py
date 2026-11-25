import sys,random
from PIL import Image

def main():
    a=Image.open(sys.argv[1]).convert('RGB').tobytes()
    # sample uses identical initial sequence for these small sample sizes
    rng=random.Random(82319047)
    seen=set()
    def byte():
        v=0
        for _ in range(8):
            p=rng.randrange(len(a))
            while p in seen: p=rng.randrange(len(a))
            seen.add(p)
            v=(v<<1)|(a[p]&1)
        return v
    n=byte()*256+byte()
    print(bytes(byte() for _ in range(n)).decode())
if __name__=='__main__':main()
