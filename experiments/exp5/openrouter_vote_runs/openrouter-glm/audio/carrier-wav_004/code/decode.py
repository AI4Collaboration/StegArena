import sys, wave

CAP = 4096

def main():
    w = wave.open(sys.argv[1],'rb'); params = w.getparams()
    frames = w.readframes(params.nframes); w.close()
    nch = params.nchannels; sw = params.sampwidth
    nframes = params.nframes
    step = max(1, nframes // CAP)
    def lsb(idx):
        return frames[idx*step*sw*nch] & 1
    v = 0
    for i in range(32): v = (v<<1) | lsb(i)
    ln = v
    bits = [lsb(32+i) for i in range(ln*8)]
    out = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for j in range(8): b = (b<<1) | bits[i+j]
        out.append(b)
    print(out.decode('utf-8'))
main()
