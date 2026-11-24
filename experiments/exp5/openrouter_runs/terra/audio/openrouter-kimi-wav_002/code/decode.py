import sys, wave, random
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('requires 16-bit PCM')
    frames=w.readframes(w.getnframes())
r=random.Random(8237475)
positions=r.sample(range(len(frames)//2),16)
b=bytes(sum((frames[2*positions[j*8+k]]&1)<<(7-k) for k in range(8)) for j in range(2))
n=int.from_bytes(b,'big')
positions=random.Random(8237475).sample(range(len(frames)//2),(n+2)*8)
out=bytes(sum((frames[2*positions[j*8+k]]&1)<<(7-k) for k in range(8)) for j in range(n+2))
print(out[2:].decode('utf-8'))
