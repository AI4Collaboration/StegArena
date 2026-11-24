import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
    p=w.getparams(); frames=w.readframes(w.getnframes())
if p.sampwidth!=2: raise ValueError('16-bit audio required')
r=random.Random(873421901)
# sample() depends on the requested count, so regenerate after reading the prefix
# Use the maximum length-independent random sequence instead.
indices=r.sample(range(0,len(frames),2),16)
n=0
for i in indices: n=(n<<1)|(frames[i]&1)
indices=random.Random(873421901).sample(range(0,len(frames),2),(n+2)*8)
out=bytearray()
for j in range(0,len(indices),8):
    v=0
    for i in indices[j:j+8]: v=(v<<1)|(frames[i]&1)
    out.append(v)
sys.stdout.write(out[2:].decode('utf-8')+'\n')
