import sys, wave, struct, random

def indices(n, count):
    r = random.Random(1337)
    return r.sample(range(n), count)

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    w = wave.open(inp); params = w.getparams()
    frames = w.readframes(w.getnframes()); w.close()
    n = len(frames)//2
    samples = list(struct.unpack('<%dh'%n, frames))
    # payload: len(2)+data, each bit repeated 3 times, spread over whole file
    payload = len(data).to_bytes(2,'big') + data
    bits = ''.join(format(b,'08b') for b in payload)
    bits = ''.join(b*3 for b in bits)
    idx = indices(n, len(bits))
    for pos, b in zip(idx, bits):
        samples[pos] = (samples[pos] & ~1) | int(b)
    w = wave.open(out,'wb'); w.setparams(params)
    w.writeframes(struct.pack('<%dh'%n, *samples)); w.close()
main()
