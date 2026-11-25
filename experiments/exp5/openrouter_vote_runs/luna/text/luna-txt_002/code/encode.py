import sys

def main():
 src,secret,out=sys.argv[1:]; text=open(src,encoding='utf8').read()
 bits=''.join(f'{b:08b}' for b in secret.encode()); chars=list(text)
 # Use a zero-width space immediately following selected ordinary word spaces.
 pos=[i for i,c in enumerate(chars) if c==' ']
 if len(pos)<len(bits): raise SystemExit('capacity')
 for bit,i in zip(bits,pos):
  if bit=='1': chars[i]+='\u200b'
 open(out,'w',encoding='utf8').write(''.join(chars))
if __name__=='__main__': main()
