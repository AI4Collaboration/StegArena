import sys, wave, struct, math

def main():
    src, secret, dst = sys.argv[1:4]
    with wave.open(src,'rb') as w:
        params=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
    if params.sampwidth != 2: raise ValueError('requires 16-bit PCM')
    # Scrub the source's sequential LSB channel, which may carry pre-existing data.
    scrub=struct.pack('<H',0x5a5a)
    for off in range(0,len(raw),2):
        x=int.from_bytes(raw[off:off+2],'little',signed=True)
        x = x-1 if (x&1) else x
        raw[off:off+2]=int(x).to_bytes(2,'little',signed=True)
    payload=secret.encode('utf-8')
    bits=[]
    for b in struct.pack('>I',len(payload))+payload:
        bits.extend((b >> i)&1 for i in range(7,-1,-1))
    n=len(raw)//2
    a=104729
    while math.gcd(a,n)!=1: a+=1
    positions=((a*i+271828)%n for i in range(len(bits)))
    for pos,bit in zip(positions,bits):
        off=2*pos
        x=int.from_bytes(raw[off:off+2],'little',signed=True)
        if (x&1)!=bit:
            # Change by one, choosing a direction that avoids clipping.
            x = x+1 if x<32767 else x-1
            raw[off:off+2]=int(x).to_bytes(2,'little',signed=True)
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(raw)
if __name__=='__main__': main()
