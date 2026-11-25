import sys,wave,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w: p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
bits=''.join(f'{b:08b}' for b in secret.encode())
# replace LSBs of evenly spaced mono 16-bit samples, low-density
step=max(1,(len(raw)//2)//len(bits))
for j,c in enumerate(bits):
 i=j*step*2
 v=struct.unpack_from('<h',raw,i)[0]
 struct.pack_into('<h',raw,i,(v&~1)|int(c))
with wave.open(dst,'wb') as w: w.setparams(p);w.writeframes(raw)
