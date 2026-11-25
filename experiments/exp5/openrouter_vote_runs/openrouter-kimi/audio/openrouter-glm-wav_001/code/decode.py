#!/usr/bin/env python3
import sys, wave, array, random
with wave.open(sys.argv[1],'rb') as w:
    ch=w.getnchannels(); sw=w.getsampwidth(); raw=w.readframes(w.getnframes())
if sw!=2: raise ValueError('16-bit PCM required')
a=array.array('h'); a.frombytes(raw)
if sys.byteorder!='little': a.byteswap()
chip=8192; rng=random.Random(0x51A7C0DE); bits=[]
for off in range(0,len(a)//ch-chip+1,chip):
    score=0
    for j in range(chip):
        pn=1 if rng.getrandbits(1) else -1
        
        k=(off+j)*ch
        score += pn*sum(a[k+c]-a[k-ch+c] for c in range(ch))
    bits.append(int(score>0))
by=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits)-7,8))
if by[:4]!=b'STG1': raise ValueError('hidden message not found')
n=int.from_bytes(by[4:6],'big'); sys.stdout.write(by[6:6+n].decode())
