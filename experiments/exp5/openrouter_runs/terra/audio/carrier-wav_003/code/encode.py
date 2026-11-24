import sys, wave, random
src, secret, dst = sys.argv[1:]
payload = secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
data = len(payload).to_bytes(2,'big') + payload
with wave.open(src, 'rb') as w:
    params = w.getparams(); frames = bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('expected 16-bit audio')
r = random.Random(81734052891)
positions = r.sample(range(len(frames)//2), len(data)*8)
for i, pos in enumerate(positions):
    bit = (data[i//8] >> (7-i%8)) & 1
    j = pos*2
    frames[j] = (frames[j] & 254) | bit
with wave.open(dst, 'wb') as w:
    w.setparams(params); w.writeframes(frames)
