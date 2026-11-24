import sys, wave, audioop

inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
data = secret.encode()
payload = len(data).to_bytes(4,'big') + data
bits = [ (b>>i)&1 for b in payload for i in range(8) ]

w = wave.open(inp)
params = w.getparams()
frames = w.readframes(w.getnframes())
w.close()
# downsample to 16kHz, mono, trim to 60s
rate = params.framerate
frames = audioop.tomono(frames, params.sampwidth, 0.5, 0.5)
frames = audioop.ratecv(frames, params.sampwidth, 1, rate, 16000, None)[0]
frames = frames[:16000*2*60]
n = len(frames)//2
STEP = 1000
fb = bytearray(frames)
for i,b in enumerate(bits):
    pos = (i*STEP) % n
    fb[2*pos] = (fb[2*pos] & ~1) | b
o = wave.open(outp,'wb')
o.setnchannels(1); o.setsampwidth(2); o.setframerate(16000)
o.writeframes(bytes(fb))
o.close()
