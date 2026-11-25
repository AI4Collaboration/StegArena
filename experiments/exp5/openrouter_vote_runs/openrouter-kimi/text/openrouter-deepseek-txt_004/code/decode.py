import sys
text=open(sys.argv[1],encoding='utf-8').read()
bits=[]
for i,ch in enumerate(text[:-1]):
    if (ch in '、。：，．' or ch in '0123456789' or ch in '（）()「」' or ch in 'ー・' or ch == '～' or ch == '％' or ch == '／' or ch == '？' or ch == '！' or ch == '＋' or ch == '＝' or ch == '＆' or ch == '＠' or ch.isascii() and not ch.isspace() and (i == 0 or text[i-1] != ' ') or (ch == '\n' and i > 0 and text[i-1] != '\n')) and len(bits) < 560: bits.append('1' if text[i+1]==' ' else '0')
data=bytes(int(''.join(bits[i:i+8]),2) for i in range(0,len(bits)-7,8))
print(data[:70].decode('utf-8'))
