import sys,wave,random,hashlib
with wave.open(sys.argv[1],'rb') as w:
    width=w.getsampwidth();data=w.readframes(w.getnframes())
# random.sample depends on requested count; fixed payload length obtained with candidate lengths.
for length in range(1,1025):
    n=length+4
    positions=random.Random(9281437).sample(range(len(data)//width),n*8)
    head=bytearray(4)
    for i,p in enumerate(positions[:32]):head[i//8]|=(data[p*width]&1)<<(7-i%8)
    mask=hashlib.shake_256(b'pcm-rounding-v2').digest(n)
    if int.from_bytes(bytes(a^b for a,b in zip(head,mask)),'big')!=length:continue
    raw=bytearray(n)
    for i,p in enumerate(positions):raw[i//8]|=(data[p*width]&1)<<(7-i%8)
    print(bytes(a^b for a,b in zip(raw,mask))[4:].decode());break
else:raise ValueError('No message')
