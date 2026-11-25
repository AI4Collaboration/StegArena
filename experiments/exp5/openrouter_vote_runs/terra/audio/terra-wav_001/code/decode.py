import sys, wave, random, hashlib
with wave.open(sys.argv[1], 'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('expected 16-bit PCM')
    frames=w.readframes(w.getnframes())
rng=random.Random(18472936)
def positions():
    used=set()
    while True:
        i=rng.randrange(len(frames)//2)*2
        if i not in used and (frames[i] & 254 or frames[i+1]):
            used.add(i); yield i
pos=positions()
def read_byte():
    b=0
    for _ in range(8): b=(b<<1)|(frames[next(pos)]&1)
    return b
mask=hashlib.shake_256(b'audio mask 715035').digest(65537)
n=((read_byte()^mask[0])<<8)|(read_byte()^mask[1])
print(bytes(read_byte()^mask[i+2] for i in range(n)).decode('utf-8'))
