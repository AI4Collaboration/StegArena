#!/usr/bin/env python3
import re,sys

def main():
    if len(sys.argv)!=2: raise SystemExit('usage: decode.py MESSAGE')
    text=open(sys.argv[1],encoding='utf-8').read()
    stream=''.join('0' if len(m.group())==1 else '1' for m in re.finditer(r' +',text))
    marker=stream.find('1'*32, len(stream)-40)
    if marker<0 or marker%8: raise SystemExit('no payload found')
    sys.stdout.write(bytes(int(stream[i:i+8],2) for i in range(0,marker,8)).decode())
if __name__=='__main__': main()
