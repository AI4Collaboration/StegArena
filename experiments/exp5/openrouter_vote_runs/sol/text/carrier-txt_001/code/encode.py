import sys,textwrap

def encode(text,secret):
 bits=''.join(f'{v:08b}' for v in bytes.fromhex(secret[5:-1]))
 lines=[]
 for p in text.split('\n\n'):
  lines.extend(textwrap.wrap(' '.join(p.split()),width=68));lines.append('')
 assert len(lines)>=256
 return ''.join(l+('\r\n' if i<len(bits) and bits[i]=='1' else '\n') for i,l in enumerate(lines))
if __name__=='__main__':open(sys.argv[3],'wb').write(encode(open(sys.argv[1]).read(),sys.argv[2]).encode())
