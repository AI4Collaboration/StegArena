#!/usr/bin/env python3
import sys,wave,struct,random,hashlib

def crypt(data):
    out=bytearray(); counter=0
    for i in range(0,len(data),32):
        key=hashlib.sha256(b'audio-position-key-7f31'+struct.pack('>I',counter)).digest()
        out.extend(a^b for a,b in zip(data[i:i+32],key)); counter+=1
    return bytes(out)
with wave.open(sys.argv[1],'rb') as w:
    raw=w.readframes(w.getnframes())
vals=struct.unpack('<%dh'%(len(raw)//2),raw)
rng=random.Random(0x51A7C9)
pos=rng.sample(range(len(vals)),6*8)
head=crypt(bytes(sum((vals[p]&1)<<(7-j) for j,p in enumerate(pos[i:i+8])) for i in range(0,48,8)))
if head[:4]!=b'STEG': raise ValueError('No message')
n=struct.unpack('>H',head[4:6])[0]; total=6+n+8
pos+=rng.sample(range(len(vals)),total*8-48)
data=crypt(bytes(sum((vals[p]&1)<<(7-j) for j,p in enumerate(pos[i:i+8])) for i in range(0,total*8,8)))
payload=data[6:6+n]
if hashlib.sha256(payload).digest()[:8]!=data[6+n:]: raise ValueError('Bad checksum')
sys.stdout.write(payload.decode().rstrip('\n'))
