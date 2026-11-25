import sys, wave, random, struct, array, math, hashlib

src, secret, dst = sys.argv[1:]
payload = secret.encode('utf-8')
if len(payload) > 65535: raise ValueError('message too long')
data = struct.pack('>H',len(payload))+payload
mask = hashlib.shake_256(b'audio mask 715035').digest(len(data))
data = bytes(a ^ b for a,b in zip(data,mask))
with wave.open(src, 'rb') as w:
    params=w.getparams(); frames=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('expected 16-bit PCM')
# Convert the excerpt to 16-bit mono.
frames = frames[:params.framerate * params.nchannels * params.sampwidth * 30]
if params.nchannels == 2:
    samples = array.array('h'); samples.frombytes(frames)
    mono = array.array('h', ((samples[i]+samples[i+1])//2 for i in range(0,len(samples),2)))
    frames = bytearray(mono[::2].tobytes())
    params = params._replace(nchannels=1, framerate=params.framerate//2)
rng=random.Random(18472936)
# Select only samples that remain non-silent after changing their low bit.
def positions():
    used=set()
    while True:
        i=rng.randrange(len(frames)//2)*2
        if i not in used and (frames[i] & 254 or frames[i+1]):
            used.add(i); yield i
pos=positions()
for b in data:
    for shift in range(7,-1,-1):
        i=next(pos); frames[i]=(frames[i]&254)|((b>>shift)&1)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(frames)
