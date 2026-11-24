import sys, wave, hashlib

def prng_stream(seed, n):
    out=bytearray(); c=0
    while len(out)<n:
        out.extend(hashlib.sha256(seed+c.to_bytes(8,'big')).digest()); c+=1
    return bytes(out[:n])

CAP=256

def main():
    w=wave.open(sys.argv[1],'rb')
    frames=w.readframes(w.getnframes()); w.close()
    n=len(frames)//4
    ks=prng_stream(b'pos',CAP*8*4)
    pos=[];idx=0;seen=set()
    while len(pos)<CAP*8:
        v=int.from_bytes(ks[idx*4:idx*4+4],'big')%n
        idx+=1
        if v in seen: continue
        seen.add(v);pos.append(v)
    mask=prng_stream(b'msk',CAP)
    bits=[(frames[p*4+1]&1) ^ ((mask[i//8]>>(7-(i%8)))&1) for i,p in enumerate(pos)]
    payload=bytearray()
    for i in range(0,CAP*8,8):
        v=0
        for b in bits[i:i+8]: v=(v<<1)|b
        payload.append(v)
    s=bytes(payload).split(b'\x00')[0].decode('utf-8')
    print(s)
main()
