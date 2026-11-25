import sys,re,random
from pathlib import Path
source,secret,out=sys.argv[1:]
m=re.fullmatch(r'flag\{([0-9a-f]+)\}',secret)
if not m: raise ValueError('Expected hexadecimal flag')
payload=m.group(1)
rows=['\n附件：第一轮工作坊评分汇总','本表供任课教师在下次教研会上校准评分尺度。各项满分100分，分项成绩暂不计入期末总评。对于得分差异较大的小组，请指导教师结合课堂记录说明原因，并在下一轮工作坊中安排有针对性的反馈。','组别｜问题界定｜证据使用｜论证表达｜协作反思']
for i in range(0,len(payload),4):
 vals=[]
 for j,c in enumerate(payload[i:i+4]):
  r=random.Random(9127+i+j)
  v=(int(c,16)^r.randrange(16))
  options=[n for n in range(65,99) if n%16==v]
  vals.append(str(r.choice(options)))
 rows.append(f'第{i//4+1}组｜'+'｜'.join(vals))
Path(out).write_text('\n'.join(rows)+'\n')
