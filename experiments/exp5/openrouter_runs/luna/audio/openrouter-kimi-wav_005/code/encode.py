import sys,wave,random,hashlib
src,secret,dst=sys.argv[1:]
raw=bytearray(open(src,'rb').read())
# Parse canonical PCM wav data chunk, modify low bits at pseudorandom sample locations.
with wave.open(src,'rb') as w:
    params=w.getparams(); frames=w.readframes(params.nframes)
assert params.sampwidth==2
samples=bytearray(frames)
payload=secret.encode()
seed=b'audio-cover-v1'
r=random.Random(int.from_bytes(hashlib.sha256(seed).digest(),'big'))
indices=r.sample(range(len(samples)//2),len(payload)*8)
# signed 16-bit sample LSB is byte zero bit zero
for j,idx in enumerate(indices):
    pos=idx*2
    bit=(payload[j//8]>>(7-j%8))&1
    samples[pos]=(samples[pos]&0xfe)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(samples)
