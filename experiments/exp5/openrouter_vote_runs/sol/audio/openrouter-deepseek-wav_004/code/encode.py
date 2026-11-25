import sys,wave,random,hashlib

def positions(n,count):
    return random.Random(731084192).sample(range(n),8192)[:count]
def mask(n):
    return hashlib.shake_256(b'audio-dither-v1').digest(n)
def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    payload=secret.encode(); payload=len(payload).to_bytes(2,'big')+payload
    payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
    for k,p in enumerate(positions(len(data)//params.sampwidth,len(payload)*8)):
        j=p*params.sampwidth; data[j]=(data[j]&254)|((payload[k//8]>>(7-k%8))&1)
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(data)
if __name__=='__main__':main()
