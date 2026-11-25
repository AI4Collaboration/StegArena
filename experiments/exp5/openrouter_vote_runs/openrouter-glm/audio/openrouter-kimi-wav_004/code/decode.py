import sys, wave, struct

def main():
    f = sys.argv[1]
    w = wave.open(f,'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    n = params.nframes*params.nchannels
    samples = struct.unpack('<%dh'%n, frames)
    # find step: assume max payload 4096 bits? we need to know length; try candidate steps
    for step in range(1, n):
        # try reading header with this step
        bits = []
        idx = 0
        ok = True
        for i in range(32):
            bits.append(samples[i*step] & 1)
        magic = bytes(int(''.join(str(b) for b in bits[i:i+8]),2) for i in range(0,32,8))
        if magic != b'STG1':
            continue
        bits = []
        for i in range(64):
            bits.append(samples[i*step] & 1)
        ln = int(''.join(map(str,bits[32:64])),2)
        if ln > 10000: continue
        total = 64 + ln*8
        bits = [samples[i*step]&1 for i in range(total)]
        by = bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,total,8))
        print(by[8:].decode('utf-8'))
        return
    raise SystemExit('not found')

main()
