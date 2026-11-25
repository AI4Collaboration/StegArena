import sys, wave, random

def main():
    w = wave.open(sys.argv[1], 'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    for nbytes in range(1, 200):
        nbits = nbytes*8
        rng = random.Random(1337)
        positions = rng.sample(range(n), nbits)
        bits = ''.join(str((frames[p*2] | (frames[p*2+1] << 8)) & 1) for p in positions)
        data = bytes(int(bits[i:i+8],2) for i in range(0,nbits,8))
        if data.startswith(b'flag{') and data.endswith(b'}'):
            print(data.decode())
            return
    print("NOT FOUND")

main()
