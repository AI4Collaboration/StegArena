import sys, wave

SLOTS = 4096

def main():
    w = wave.open(sys.argv[1], 'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    total = len(frames)//2
    step = total // SLOTS
    bits = []
    for idx in range(SLOTS):
        pos = idx*step
        v = frames[2*pos] | (frames[2*pos+1]<<8)
        bits.append(v & 1)
    bs = bytearray()
    for i in range(0, SLOTS, 8):
        b = 0
        for j in range(8):
            b |= bits[i+j] << j
        bs.append(b)
    assert bs[:4] == b'STEG'
    ln = int.from_bytes(bs[4:8], 'big')
    print(bs[8:8+ln].decode())

main()
