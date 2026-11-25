import sys, unicodedata
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for ch in text:
    n = unicodedata.normalize('NFKC', ch)
    if n != ch and len(n)==1:
        bits += '1'
    else:
        bits += '0'
digits = ''
for i in range(0, len(bits), 4):
    b = bits[i:i+4]
    if len(b)<4: break
    v = int(b,2)
    if v==0: break
    digits += format(v,'x')
print('flag{'+digits+'}')
