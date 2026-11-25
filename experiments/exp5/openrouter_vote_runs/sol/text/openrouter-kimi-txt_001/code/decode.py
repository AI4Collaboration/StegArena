import sys,pathlib
bits=[]
for p in pathlib.Path(sys.argv[1]).read_text().split('\n\n'):
 lines=p.splitlines()
 for line in lines[:-1]:bits.append(str(len(line.split())%2))
print('flag{'+int(''.join(bits[:256]),2).to_bytes(32,'big').hex()+'}')
