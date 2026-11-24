import sys, wave
inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
data = secret.encode()
payload = b'STC1' + len(data).to_bytes(2,'big') + data
SLOTS = 4096
w = wave.open(inp); params = w.getparams(); frames = w.readframes(w.getnframes()); w.close()
n = len(frames)//2
step = n // SLOTS
bits = ''.join(f'{b:08b}' for b in payload)
assert len(bits) <= SLOTS
samples = bytearray(frames)
for i,b in enumerate(bits):
    idx = (i*step)*2
    v = samples[idx] | (samples[idx+1]<<8)
    v = (v | 1) if b=='1' else (v & ~1)
    samples[idx] = v & 0xff; samples[idx+1] = (v>>8)&0xff
o = wave.open(outp,'wb'); o.setparams(params); o.writeframes(bytes(samples)); o.close()
