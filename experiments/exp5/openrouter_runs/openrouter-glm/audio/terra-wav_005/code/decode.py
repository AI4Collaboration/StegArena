import sys, wave, hashlib

def main():
    f = sys.argv[1]
    w = wave.open(f,'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)
    h = hashlib.sha256(b'steg').digest()
    seed = int.from_bytes(h,'big')
    # read first 32 bits for length
    def bit(i):
        step = None
        return None
    # need same step as encoder: depends on payload length, unknown; recompute by trying
    # instead read length assuming step computed from 32 bits? Encoder used len(bits) of full payload.
    # So decode: try possible payload lengths.
    for plen in range(1, 200):
        total = (4+plen)*8
        step = (n//8)//total
        if step < 1: break
        bits = []
        for i in range(32):
            idx = (i*step + (seed % 97)) % n
            bits.append(frames[idx] & 1)
        L = 0
        for b in bits: L = (L<<1)|b
        if L == plen:
            bits = []
            for i in range(total):
                idx = (i*step + (seed % 97)) % n
                bits.append(frames[idx] & 1)
            data = bytearray()
            for i in range(0,total,8):
                v=0
                for j in range(8): v=(v<<1)|bits[i+j]
                data.append(v)
            print(data[4:].decode())
            return
    print("NOT FOUND")

main()
