#!/usr/bin/env python3
import sys,re

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py <input> <secret> <output>')
    text=open(sys.argv[1],encoding='utf-8').read()
    m=re.fullmatch(r'flag\{([0-9a-fA-F]{64})\}',sys.argv[2])
    if not m: raise ValueError('expected flag followed by 64 hexadecimal digits')
    payload=b'F'+bytes.fromhex(m.group(1))
    bits=''.join(f'{b:08b}' for b in payload)
    text=re.sub(r'(?<=[、。]) +','',text)
    positions=[i for i,c in enumerate(text) if c==' ']
    if len(positions)<len(bits): raise ValueError('insufficient carrier capacity')
    out=[]; last=0
    for pos,bit in zip(positions,bits):
        out.append(text[last:pos]); out.append(' ' if bit=='1' else ''); last=pos+1
    out.append(text[last:])
    open(sys.argv[3],'w',encoding='utf-8',newline='').write(''.join(out))
if __name__=='__main__': main()
