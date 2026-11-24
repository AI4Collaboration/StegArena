import sys, wave, struct
sys.path.insert(0,'/workspace/code')
from common import positions

def main():
    f = sys.argv[1]
    w = wave.open(f); params = w.getparams(); n = w.getnframes()
    raw = w.readframes(n*params.nchannels*params.sampwidth); w.close()
    samples = struct.unpack('<%dh' % (n*params.nchannels), raw)
    total = len(samples)
    idxs = positions(total, 32)
    hdr = 0
    for bit_i, pos in enumerate(idxs):
        hdr |= (samples[pos] & 1) << bit_i
    ln = int.from_bytes(hdr.to_bytes(4,'big'),'big')
    idxs = positions(total, (ln+4)*8)
    payload = bytearray(ln+4)
    for bit_i, pos in enumerate(idxs):
        byte_i, bit = divmod(bit_i, 8)
        payload[byte_i] |= (samples[pos] & 1) << bit
    print(payload[4:].decode())
main()
