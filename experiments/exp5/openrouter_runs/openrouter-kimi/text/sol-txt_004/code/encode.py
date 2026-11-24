import sys,re
from pathlib import Path
src, secret, dst = sys.argv[1:]
m = re.fullmatch(r'flag\{([0-9a-fA-F]+)\}', secret)
if not m or len(m.group(1)) != 64: raise ValueError('expected flag containing 64 hexadecimal digits')
bits = ''.join(f'{b:08b}' for b in bytes.fromhex(m.group(1)))
lines = Path(src).read_text(encoding='utf-8').splitlines()
slots = [(i,j) for i,line in enumerate(lines) for j in range(len(line.rstrip(' \t')),len(line))]
if len(bits) > len(slots): raise ValueError('secret too long for carrier')
lines = list(lines)
for bit,(i,j) in zip(bits,slots):
    line=lines[i]
    lines[i]=line[:j]+('\t' if bit=='1' else ' ')+line[j+1:]
Path(dst).write_text('\n'.join(lines)+'\n',encoding='utf-8')
