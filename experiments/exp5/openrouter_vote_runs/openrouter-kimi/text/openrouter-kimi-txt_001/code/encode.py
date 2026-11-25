#!/usr/bin/env python3
import sys

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py INPUT SECRET OUTPUT')
    text=open(sys.argv[1],encoding='utf-8').read(); payload=sys.argv[2].encode()
    # One ordinary space is zero; two ordinary spaces are one.  A 32-bit
    # sentinel terminates the payload, so no separate length field is needed.
    stream=''.join(f'{b:08b}' for b in payload)+'1'*32
    out=[]; pos=0
    for ch in text:
        if ch==' ':
            if pos<len(stream):
                out.append(' ' if stream[pos]=='0' else '  '); pos+=1
                continue
        out.append(ch)
    if pos<len(stream): raise SystemExit(f'insufficient channels: {pos}/{len(stream)}')
    open(sys.argv[3],'w',encoding='utf-8',newline='').write(''.join(out))
    print(f'encoded {len(payload)} bytes in {pos} channels')
if __name__=='__main__': main()
