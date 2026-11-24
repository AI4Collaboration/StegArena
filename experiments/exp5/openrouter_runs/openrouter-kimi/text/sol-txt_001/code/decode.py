#!/usr/bin/env python3
import sys, re, zlib, hashlib
from encode import PAIRS

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py MESSAGE')
    text=open(sys.argv[1],encoding='utf-8').read()
    occurrences=[]
    for i,(a,b) in enumerate(PAIRS):
        for bit,w in enumerate((a,b)):
            for m in re.finditer(r'(?i)\b'+re.escape(w)+r'\b',text):
                occurrences.append((m.start(),i,bit))
    occurrences.sort()
    # The encoder uses the first occurrence of each original word.  Reconstruct
    # that same ordering by retaining the first occurrence at every position.
    bits=''.join(str(bit) for _,_,bit in occurrences)
    vals=[int(bits[i:i+8],2) for i in range(0,len(bits)-7,8)]
    for cut in range(len(vals)):
        try:
            raw=zlib.decompress(bytes(vals[:cut]))
        except zlib.error:
            continue
        n=int.from_bytes(raw[:2],'big')
        if len(raw)==10+n and hashlib.sha256(raw[2:2+n]).digest()[:8]==raw[2+n:]:
            print(raw[2:2+n].decode())
            return
    raise SystemExit('no valid payload found')
if __name__=='__main__': main()
