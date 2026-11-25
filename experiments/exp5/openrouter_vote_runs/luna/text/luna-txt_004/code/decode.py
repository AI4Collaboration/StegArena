import sys
s=open(sys.argv[1],encoding='utf-8').read()
print(''.join(chr(ord(c)-0xE0000) for c in s if 0xE0000<=ord(c)<=0xE007F),end='')
