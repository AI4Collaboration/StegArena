import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in sys.argv[2].encode())
open(sys.argv[3],'w',encoding='utf8').write(s+'\n'+''.join('\t' if x=='1' else ' ' for x in bits))
