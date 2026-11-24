import sys,re
s=open(sys.argv[1],encoding='utf8').read(); block=s.split('For the next discussion, please refer to the following records')[1].split('The reference numbers')[0]; refs=re.findall(r'reference ([a-f0-9]{16})',block); assert len(refs)==4; print('flag{'+''.join(refs)+'}')
