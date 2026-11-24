import sys, wave, random

def read_bits(data, positions):
    return [data[p*4] & 1 for p in positions]

def bytes_from_bits(bits):
    out = bytearray()
    for i in range(len(bits)//8):
        v = 0
        for j in range(8):
            v |= bits[i*8+j] << j
        out.append(v)
    return bytes(out)

def main():
    f = sys.argv[1]
    w = wave.open(f,'rb')
    params = w.getparams()
    data = w.readframes(params.nframes)
    w.close()
    nsamples = len(data)//4
    rnd = random.Random(1337)
    pos_hdr = sorted(rnd.sample(range(nsamples), 32))
    length = int.from_bytes(bytes_from_bits(read_bits(data, pos_hdr)), 'big')
    total = 32 + length*8
    rnd = random.Random(1337)
    positions = sorted(rnd.sample(range(nsamples), total))
    bits = read_bits(data, positions)
    print(bytes_from_bits(bits[32:]).decode())

main()
