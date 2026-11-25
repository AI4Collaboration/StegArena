import sys, wave, hashlib

def main():
    w = wave.open(sys.argv[1],'rb')
    frames = w.readframes(w.getnframes()); w.close()
    n = len(frames)//2
    for total in range(40, 40+8*300):
        positions=[]; seen=set()
        for i in range(total):
            while True:
                h = hashlib.sha256(str(i).encode()+b'|audio-index').hexdigest()
                p = int(h[:16],16) % n
                if p not in seen:
                    seen.add(p); positions.append(p); break
        bits = ''.join(str(((frames[2*p] | (frames[2*p+1]<<8))>>1) & 1) for p in positions)
        ln = int(bits[:32],2)
        if 0 < ln <= 250 and 32+8*ln == total:
            data = bytes(int(bits[32+8*i:40+8*i],2) for i in range(ln))
            print(data.decode()); return
main()
