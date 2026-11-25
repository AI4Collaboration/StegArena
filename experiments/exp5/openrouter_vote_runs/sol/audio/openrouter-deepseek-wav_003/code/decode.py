import sys,wave,random,struct,zlib
with wave.open(sys.argv[1],'rb') as w:
    data=w.readframes(w.getnframes())
r=random.Random(990421)
# random.sample depends on count; select the same fixed number of positions by deriving message length through trial.
for length in range(1,1025):
    count=(length+8)*8
    ps=random.Random(990421).sample(range(len(data)//2),count)
    head=0
    for p in ps[:32]:head=(head<<1)|(data[p*2]&1)
    if head!=length:continue
    out=bytearray(count//8)
    for i,p in enumerate(ps):out[i//8]|=(data[p*2]&1)<<(7-i%8)
    msg=out[4:-4]
    if zlib.crc32(msg)==struct.unpack('>I',out[-4:])[0]:
        print(msg.decode());break
else:raise ValueError('No message')
