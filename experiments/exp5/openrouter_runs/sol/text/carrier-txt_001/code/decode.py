import sys,math,hashlib
from pathlib import Path
from encode import PAT,LOOKUP

def decode(text):
    words=[m[0].lower() for m in PAT.finditer(text)]
    selected=[int(w==LOOKUP[w][1]) for w in words]
    n=len(words);k=sum(selected);rank=0
    for i,bit in enumerate(selected):
        if bit:
            rank+=math.comb(n-i-1,k) if k<=n-i-1 else 0
            k-=1
    # A flag uses a 35-byte frame. Other messages can be found by their length field.
    maxsize=(math.comb(n,sum(selected)).bit_length()+7)//8
    for size in range(3,maxsize+1):
        if rank>=256**size:continue
        mask=hashlib.shake_256(b'word selection v3').digest(size)
        data=bytes(a^b for a,b in zip(rank.to_bytes(size,'big'),mask))
        if size==33 and data[0]==1: return 'flag{'+data[1:].hex()+'}'
        if int.from_bytes(data[:2],'big')!=size-2: continue
        payload=data[2:]
        if payload[0]==1 and len(payload)==33: return 'flag{'+payload[1:].hex()+'}'
        if payload[0]==0:return payload[1:].decode()
    raise ValueError('invalid message')

if __name__=='__main__':print(decode(Path(sys.argv[1]).read_text()))
