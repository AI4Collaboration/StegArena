import sys
src,secret,dst=sys.argv[1:]
text=open(src,encoding='utf-8').read()
text='\n\n'.join(text.split('\n\n')[:3]).rstrip()+'\n'
open(dst,'w',encoding='utf-8').write(text)
