import sys, wave, struct

def main():
    w = wave.open(sys.argv[1])
    params = w.getparams()
    n = w.getnframes()
    raw = w.readframes(n)
    w.close()
    samples = struct.unpack('<%dh' % (n*params.nchannels), raw)
    total = len(samples)
    for step in range(1, total//36 + 1):
        if step*36 > total: break
        bits = [samples[i*step] & 1 for i in range(36)]
        ln = int(''.join(map(str,bits)),2)
        if 0 < ln < 1000 and step*(36+8*ln) <= total:
            bits = [samples[i*step] & 1 for i in range(36+8*ln)]
            bs = bytearray(int(''.join(map(str,bits[i:i+8])),2) for i in range(36,36+8*ln,8))
            try:
                s = bs.decode()
                if s.startswith('flag{') and s.endswith('}'):
                    print(s, end='')
                    return
            except Exception:
                pass
    print('DECODE FAILED')

main()
