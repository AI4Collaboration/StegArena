import sys,wave,random,struct

def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as f:
        params=f.getparams(); data=bytearray(f.readframes(f.getnframes()))
    payload=secret.encode(); payload=struct.pack('>H',len(payload))+payload
    positions=random.Random(9137431).sample(range(len(data)//params.sampwidth),len(payload)*8)
    for k,pos in enumerate(positions):
        offset=pos*params.sampwidth
        data[offset]=(data[offset]&254)|((payload[k//8]>>(7-k%8))&1)
    with wave.open(dst,'wb') as f:
        f.setparams(params); f.writeframes(data)
if __name__=='__main__':main()
