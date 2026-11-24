import sys, wave, random, struct, hashlib
src, secret, dst = sys.argv[1:]
payload = secret.encode('utf-8')
packet = struct.pack('>I', len(payload)) + payload + hashlib.sha256(payload).digest()[:8]
with wave.open(src, 'rb') as f:
    params = f.getparams(); data = bytearray(f.readframes(params.nframes))
if params.sampwidth != 2: raise ValueError('requires 16-bit PCM')
count = len(data)//2
# Replace the pre-existing sequential LSB message in the source audio.
clean_rng = random.Random(0x9823ab71)
for p in range(min(1024, count)):
    data[p*2] = (data[p*2] & 0xfe) | clean_rng.getrandbits(1)
rng = random.Random(0x713A459D27B4C56)
positions = []
seen = set()
while len(positions) < len(packet)*8:
    p = rng.randrange(count)
    if p not in seen:
        seen.add(p); positions.append(p)
for i,p in enumerate(positions):
    bit = (packet[i//8] >> (7-i%8)) & 1
    offset = p*2
    data[offset] = (data[offset] & 0xfe) | bit
with wave.open(dst,'wb') as f:
    f.setparams(params); f.writeframes(data)
