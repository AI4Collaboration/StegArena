import re
pairs=[('学生','同学'),('教师','老师'),('资料','材料'),('评价','评估'),('应当','应该'),('相关','有关'),('依据','根据'),('需要','需'),('具体','详细'),('提供','给予'),('选择','选取'),('过程','进程'),('安排','规划'),('通过','借助'),('同时','并且')]
def expr(a,b):
 if a=='学生': return r'(?:学生(?!科)|(?<!共)同学(?!科))'
 if a=='需要': return r'(?:需要|需(?!要|求))'
 return '(?:'+re.escape(a)+'|'+re.escape(b)+')'
pat=re.compile('|'.join(expr(a,b) for a,b in pairs));base={b:a for a,b in pairs}; alt=dict(pairs)
def matches(s): return list(pat.finditer(s))
