import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
# Sampling uses a fixed maximum count to allow decoding the length independently.
rng=random.Random(5318757)
# random.sample's selections depend on count; try supported payload lengths.
for size in range(4,1029):
 positions=rng.sample(range(len(data)//2),size*8)
 rng.seed(5318757)
 head=0
 for pos in positions[:32]:head=(head<<1)|(data[2*pos]&1)
 if head!=size-4:continue
 out=bytearray()
 for i in range(32,len(positions),8):
  x=0
  for pos in positions[i:i+8]: x=(x<<1)|(data[2*pos]&1)
  out.append(x)
 try:
  print(out.decode());break
 except UnicodeDecodeError:pass
else:raise ValueError('No payload')
