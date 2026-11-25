import sys,wave,random

def main():
    with wave.open(sys.argv[1],'rb') as f:
        width=f.getsampwidth(); data=f.readframes(f.getnframes())
    # sample() uses a prefix-stable pool-free algorithm for these small payloads.
    rng=random.Random(9137431)
    positions=rng.sample(range(len(data)//width),16)
    def extract(positions):
        out=bytearray()
        for i in range(0,len(positions),8):
            v=0
            for p in positions[i:i+8]:v=(v<<1)|(data[p*width]&1)
            out.append(v)
        return out
    n=int.from_bytes(extract(positions),'big')
    positions=random.Random(9137431).sample(range(len(data)//width),(n+2)*8)
    print(extract(positions)[2:].decode())
if __name__=='__main__':main()
