import re
pairs=[('学生','同学'),('教师','老师'),('应当','应'),('能够','可以'),('资料','材料'),('评价','评估'),('需要','须'),('以及','及'),('相关','有关'),('审阅','审查'),('及时','尽快'),('协作','合作'),('获得','得到'),('持续','不断'),('核查','检查')]
pat=re.compile('|'.join(a for a,b in pairs)); lookup=dict(pairs)
def candidates(s):
 for m in pat.finditer(s):
  a=m[0]; start,end=m.span()
  if a=='学生' and (s[max(0,start-1):start]=='同' or s[end:end+1]=='科'): continue
  if a=='教师' and s[max(0,start-1):start] in ('任','的'): continue
  if a=='资料' and s[end:end+1] in ('包','库'): continue
  if a=='评价' and s[end:end+1] in ('值',): continue
  if a=='完成' and s[end:end+1] in ('性','后','时'): continue
  if a=='帮助' and s[end:end+1] in ('教','学'): continue
  yield start,end,lookup[a]
