import sys
s=open(sys.argv[1],encoding='utf-8').read()
bits=''.join('0' if c=='。' else '1' for c in s if c in '。？')
print('flag{'+int(bits[:256],2).to_bytes(32,'big').hex()+'}')
