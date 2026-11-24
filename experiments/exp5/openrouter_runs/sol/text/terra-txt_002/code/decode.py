import sys
lines=[x for x in open(sys.argv[1]).read().splitlines() if len(x)>=40]
bits=''.join(str(len(x)%2) for x in lines[:256])
print('flag{'+f'{int(bits,2):064x}'+'}')
