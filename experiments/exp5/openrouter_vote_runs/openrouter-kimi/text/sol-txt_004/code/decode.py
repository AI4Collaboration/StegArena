#!/usr/bin/env python3
import sys
from encode import PAIRS, carriers

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message file>')
    text=open(sys.argv[1],encoding='utf-8').read()
    bits=''.join('1' if text.startswith(kana,i) else '0' for i,original,kana in carriers(text))
    data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
    end=data.find(b'}')
    if data.startswith(b'flag{') and end >= 0: data=data[:end+1]
    sys.stdout.write(data.decode())
if __name__ == '__main__': main()
