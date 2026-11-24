import sys,wave,random
with wave.open(sys.argv[1],'rb') as f:
 p=f.getparams(); audio=f.readframes(p.nframes)
# sample length affects the generator's selection; encode uses a fixed-size reservoir
# recover length by testing practical message sizes
for n in range(4,4097):
 rng=random.Random(7391248201)
 positions=rng.sample(range(len(audio)//p.sampwidth),n*8)
 data=bytearray(n)
 for j,pos in enumerate(positions): data[j//8]|=(audio[pos*p.sampwidth]&1)<<(7-j%8)
 if int.from_bytes(data[:4],'big')==n-4:
  try: text=data[4:].decode()
  except UnicodeDecodeError: continue
  print(text); break
else: raise ValueError('No message')
