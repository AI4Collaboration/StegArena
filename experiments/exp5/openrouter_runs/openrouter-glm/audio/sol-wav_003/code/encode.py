import sys, wave, random

def positions(n, rnd):
    seen=set()
    while True:
        p=rnd.randrange(0,n)
        if p not in seen:
            seen.add(p); yield p

def main(inp, secret, outp):
    with wave.open(inp,'rb') as w:
        p=w.getparams(); data=w.readframes(p.nframes)
    payload=secret.encode('utf-8')
    bits=[1]+[int(b) for b in format(len(payload),'032b')]
    bits+= [int(b) for b in ''.join(f'{byte:08b}' for byte in payload)]
    bits+= [0]*16  # terminator
    n=len(data)//2
    rnd=random.Random(20241124)
    gen=positions(n,rnd)
    s=bytearray(data)
    for b in bits:
        p0=next(gen); off=p0*2
        v=s[off]|(s[off+1]<<8)
        v=(v&~1)|b
        s[off]=v&0xFF; s[off+1]=(v>>8)&0xFF
    with wave.open(outp,'wb') as w:
        w.setparams(p); w.writeframes(bytes(s))

main(sys.argv[1], sys.argv[2], sys.argv[3])
