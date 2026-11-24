import sys
text=open(sys.argv[1],encoding='utf-8').read()
bits=''.join('1' if c=='\u200b' else '0' for c in text if c in ' \u200b')
raw=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
end=raw.find(b'}')
print(raw[:end+1].decode())
