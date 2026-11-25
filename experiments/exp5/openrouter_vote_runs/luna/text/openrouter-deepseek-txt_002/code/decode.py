import sys
s=open(sys.argv[1],encoding='utf8').read(); n=len('flag{350ec56acf856fced3bdca6aa48dfa2a3696cef23b0ed1413eddb60dcd3cddab}')*8
b=''.join('1' if c=='\u00a0' else '0' for c in s if c in (' ','\u00a0'))[:n]
print(bytes(int(b[i:i+8],2) for i in range(0,len(b),8)).decode())
