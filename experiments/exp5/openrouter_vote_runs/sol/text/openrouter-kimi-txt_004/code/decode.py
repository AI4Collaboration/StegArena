import sys
s=open(sys.argv[1],encoding='utf-8').read()
lens=[len(line) for para in s.strip().split('\n\n') for line in para.splitlines()[:-1]]
bits=''.join(f'{(n-48):03b}' for n in lens)[:256]
print('flag{'+int(bits,2).to_bytes(32,'big').hex()+'}')
