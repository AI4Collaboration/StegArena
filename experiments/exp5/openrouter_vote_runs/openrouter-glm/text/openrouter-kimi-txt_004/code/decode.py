import sys
txt=open(sys.argv[1],encoding='utf-8').read()
bits=''
for ch in txt:
    if ch=='\U000E0100': bits+='0'
    elif ch=='\U000E0101': bits+='1'
chars=[bits[i:i+8] for i in range(0,len(bits),8)]
s=''.join(chr(int(c,2)) for c in chars if len(c)==8 and int(c,2)>0)
print(s)
