#!/usr/bin/env python3
import re,sys,hashlib
from encode import PAIRS

def main():
    if len(sys.argv)!=2: raise SystemExit('usage: decode.py <message file>')
    text=open(sys.argv[1],encoding='utf-8').read()
    choices={a:b for a,b in PAIRS}
    reverse={b:a for a,b in PAIRS}
    pattern=re.compile(r'(?<!\w)(?:'+'|'.join(map(re.escape,sorted(list(choices)+list(reverse),key=len,reverse=True)))+r')(?!\w)')
    bits=[]
    matches=list(pattern.finditer(text))
    matches=[(i,m) for i,m in enumerate(matches)]
    matches.sort(key=lambda im: hashlib.sha256(str(im[0]).encode()).digest())
    matches=[m for _,m in sorted(matches[:256],key=lambda im:im[1].start())]
    for match in matches:
        word=match.group()
        if word in choices: bits.append('0')
        else:
            original=reverse[word]
            bits.append('1')
        if len(bits)==256: break
    if len(bits)!=256: raise ValueError('incomplete payload')
    print('flag{'+int(''.join(bits),2).to_bytes(32,'big').hex()+'}')
if __name__=='__main__': main()
