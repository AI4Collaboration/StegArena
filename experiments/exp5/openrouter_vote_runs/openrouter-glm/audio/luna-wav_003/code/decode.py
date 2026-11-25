import sys, wave, hashlib

def main():
    f = sys.argv[1]
    w = wave.open(f,'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    # find magic by scanning LSBs at various steps? we used step based on n unknown.
    # instead: recover by trying steps
    samples = frames[0::2]
    for step in range(1, 2001):
        bits = [samples[i*step] & 1 for i in range(4*8)]
        magic = bytes(int(''.join(str(b) for b in bits[i*8:(i+1)*8]),2) for i in range(4))
        if magic == b'STEG':
            # read length
            lb = [samples[(32+i)*step] & 1 for i in range(32)]
            ln = int(''.join(map(str,lb)),2)
            if ln > 10000: continue
            total = 32+32+ln*8+16*8
            bb = [samples[i*step]&1 for i in range(total)]
            by = bytes(int(''.join(map(str,bb[i*8:(i+1)*8])),2) for i in range(total//8))
            data = by[8:8+ln]
            if hashlib.md5(data).digest() == by[8+ln:8+ln+16]:
                print(data.decode())
                return
    print("NOT FOUND")
main()
