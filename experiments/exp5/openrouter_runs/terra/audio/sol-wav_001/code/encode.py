import wave, sys, random, struct
src, secret, dst = sys.argv[1:]
with wave.open(src, 'rb') as w:
    params = w.getparams()
    audio = bytearray(w.readframes(w.getnframes()))
# Remove pre-existing contiguous LSB payload from the supplied carrier.
cleaner = random.Random(721638)
for pos in range(1024):
    offset = pos * params.sampwidth
    audio[offset] = (audio[offset] & 254) | cleaner.getrandbits(1)
payload = secret.encode('utf-8')
if len(payload) > 65535: raise ValueError('secret too long')
packet = struct.pack('>H', len(payload)) + payload
rng = random.Random(0x42b7a916)
positions = rng.sample(range(len(audio)//params.sampwidth), len(packet)*8)
for i, pos in enumerate(positions):
    bit = (packet[i//8] >> (7-i%8)) & 1
    offset = pos*params.sampwidth
    audio[offset] = (audio[offset] & 247) | (bit << 3)
with wave.open(dst, 'wb') as w:
    w.setparams(params)
    w.writeframes(audio)
