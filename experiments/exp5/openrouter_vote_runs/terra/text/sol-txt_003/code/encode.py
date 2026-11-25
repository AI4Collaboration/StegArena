import sys,re
s=open(sys.argv[1],encoding='utf-8').read(); h=re.fullmatch(r'flag\{([0-9a-f]{64})\}',sys.argv[2])[1]
s=re.sub(r'\nReference identifier \(Base64\): .*\n?', '',s)
s=s.replace('此致\n彭鑫','附件：课程讨论材料（内部归档编号：'+h+'）\n\n此致\n彭鑫')
open(sys.argv[3],'w',encoding='utf-8').write(s)
