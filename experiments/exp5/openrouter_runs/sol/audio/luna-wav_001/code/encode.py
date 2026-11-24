import sys,wave,random,hashlib,struct

def positions(n,k):
    return random.Random(817243619).sample(range(n//2),k)
def mask(n):
    return hashlib.shake_256(b'audio-dither-v1').digest(n)
def main():
    source,secret,out=sys.argv[1:]
    with wave.open(source,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(min(w.getnframes(),w.getframerate()*60)))
    msg=secret.encode(); payload=struct.pack('>I',len(msg))+msg
    payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
    for j,p in enumerate(positions(len(data),8192)[:len(payload)*8]):
        data[2*p]=(data[2*p]&254)|((payload[j//8]>>(j%8))&1)
    with wave.open(out,'wb') as w:
        w.setparams(params);w.writeframes(data)
if __name__=='__main__':main()
