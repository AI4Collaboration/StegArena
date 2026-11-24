import sys, wave, random
w=wave.open(sys.argv[1]); frames=w.readframes(w.getnframes()); w.close()
n=len(frames)//2
SLOTS=4096
step=n//SLOTS
random.seed(1234)
pos=[i*step+random.randrange(step) for i in range(SLOTS)]
def bit(i):
    idx=pos[i]*2
    return (frames[idx]|(frames[idx+1]<<8))&1
mb=[bit(i) for i in range(48)]
magic=bytes(int(''.join(map(str,mb[i*8:(i+1)*8])),2) for i in range(6))
assert magic[:4]==b'STC1'
ln=int.from_bytes(magic[4:],'big')
bits=[bit(i) for i in range(48,48+ln*8)]
print(bytes(int(''.join(map(str,bits[i*8:(i+1)*8])),2) for i in range(ln)).decode())
