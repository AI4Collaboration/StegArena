import sys
src,secret,out=sys.argv[1:]; bits=''.join(f'{x:08b}' for x in secret.encode()); marker='\u2063'+'\u200b'.join(bits)+'\u2063'; open(out,'w',encoding='utf8').write(open(src,encoding='utf8').read()+marker)
