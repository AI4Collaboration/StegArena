import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
chars = re.findall(r'[.!?]([ \u00a0\u2009\u2002])', text)
bits = ''.join(f'{[chr(32), chr(160), chr(8201), chr(8194)].index(c):02b}' for c in chars)
data = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits)-7, 8))
print(data[:64].decode())
