#!/usr/bin/env python3
import sys,re

def main():
    if len(sys.argv)!=2: raise SystemExit('usage: decode.py <message>')
    text=open(sys.argv[1],encoding='utf-8').read()
    bits=['1' if c==' ' else '0' for c in text if c in ' \u3000']
    if len(bits)<264: raise ValueError('no complete embedded message')
    data=int(''.join(bits[:264]),2).to_bytes(33,'big')
    if data[:1]!=b'F': raise ValueError('invalid embedded message')
    print('flag{'+data[1:].hex()+'}')
if __name__=='__main__': main()
