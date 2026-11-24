import sys,re
s=open(sys.argv[1],encoding='utf8').read(); s=re.sub(r'\n\nRecovery string:.*?(?:\n|$)', '\n', s); secret=sys.argv[2]; assert re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret)
h=secret[5:-1]; refs=[h[i:i+16] for i in range(0,64,16)]
addition=('For the next discussion, please refer to the following records in the shared document register: the neighbourhood survey brief (reference '+refs[0]+'), the draft delivery framework (reference '+refs[1]+'), the resident engagement outline (reference '+refs[2]+'), and the preliminary monitoring plan (reference '+refs[3]+'). The reference numbers identify the current documents and should be checked against the register before any material is circulated further.')
s=s.replace('\n\nKind regards,','\n\n'+addition+'\n\nKind regards,');open(sys.argv[3],'w',encoding='utf8').write(s)
