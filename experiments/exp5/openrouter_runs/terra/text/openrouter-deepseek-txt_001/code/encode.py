import sys
s=open(sys.argv[1]).read(); data=bytes.fromhex(sys.argv[2][5:-1]); spaces=[i for i,c in enumerate(s) if c==' ']; count=len(spaces)//len(data)
if count<256: # use two base-16 digits per byte
 digits=[x for b in data for x in (b>>4,b&15)]; count=len(spaces)//len(digits)
else:digits=list(data)
if count<16:raise ValueError('insufficient text')
pos={spaces[i*count+d] for i,d in enumerate(digits)}
open(sys.argv[3],'w').write(''.join(c+('\u200b' if i in pos else '') for i,c in enumerate(s)))
