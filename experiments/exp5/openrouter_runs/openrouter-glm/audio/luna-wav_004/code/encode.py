import sys, wave, struct
sys.path.insert(0,'/workspace/code')
from common import positions

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    w = wave.open(inp); params = w.getparams(); n = w.getnframes()
    raw = w.readframes(n*params.nchannels*params.sampwidth); w.close()
    samples = list(struct.unpack('<%dh' % (n*params.nchannels), raw))
    total = len(samples)
    idxs = positions(total, len(payload)*8)
    for bit_i, pos in enumerate(idxs):
        byte_i, bit = divmod(bit_i, 8)
        b = (payload[byte_i] >> bit) & 1
        if samples[pos] & 1 != b:
            samples[pos] ^= 1
    raw2 = struct.pack('<%dh' % total, *samples)
    w2 = wave.open(out,'wb'); w2.setparams(params); w2.writeframes(raw2); w2.close()
main()
