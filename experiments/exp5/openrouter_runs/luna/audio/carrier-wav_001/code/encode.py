import sys,wave,struct
src,secret,out=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=w.readframes(p.nframes)
a=list(struct.unpack('<'+'h'*(len(raw)//2),raw)); bits=''.join(f'{x:08b}' for x in secret.encode())
for i,b in enumerate(bits): a[i]=(a[i]&~1)|int(b)
with wave.open(out,'wb') as w:w.setparams(p);w.writeframes(struct.pack('<'+'h'*len(a),*a))
