import sys,wave,random
src,key,dst=sys.argv[1:]
msg=(key+'\0').encode(); rng=random.Random(741926)
mask=bytes(rng.randrange(256) for _ in msg); enc=bytes(a^b for a,b in zip(msg,mask)); bits=''.join(f'{x:08b}' for x in enc)
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
 positions=random.Random(389721).sample(range(len(raw)//2),len(bits))
 for pos,bit in zip(positions,bits):
  i=pos*2; v=raw[i]|raw[i+1]<<8; v=(v&~1)|int(bit);raw[i]=v&255;raw[i+1]=v>>8
with wave.open(dst,'wb') as w:w.setparams(p);w.writeframes(raw)
